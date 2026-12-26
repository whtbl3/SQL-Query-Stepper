"""Original interview practice: isolated, resource-bounded read-only DuckDB queries."""

import json
import os
import re
import threading
import time
from functools import lru_cache
from pathlib import Path

import duckdb
import sqlglot
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field, ValidationError
from sqlglot import exp
from sqlglot.errors import SqlglotError
from starlette.concurrency import run_in_threadpool

from . import (
    access,
    interview_engines,
    interview_pg,
    pg_formats,  # noqa: F401  (PostgreSQL month and day names in TO_CHAR)
    premium_api,
    rewards,
)
from .interview_engines import ENGINES, cell, matches, value_key  # noqa: F401

router = APIRouter(prefix="/api/interviews", tags=["interviews"])
CATALOG = Path(__file__).resolve().parents[2] / "datasets/interview_cases/catalog.json"
# Chalkline's own problems with their data in each case (scripts/build_sql_originals.py,
# 2026-11-27). Committed and always on, unlike the local copies below.
ORIGINALS = Path(__file__).resolve().parents[2] / "datasets/interview_cases/originals.json"
# Personal study copies of third-party questions (scripts/build_local_interview_sources.py).
# Git ignored, so the file exists only on the machine that crawled it; "0" turns it off.
LOCAL_CASES = Path(__file__).resolve().parents[2] / ".local/interview-sources/cases.json"
# The owner's own problem set (scripts/build_practice_interview_sources.py), also git ignored.
LOCAL_PRACTICE = Path(__file__).resolve().parents[2] / ".local/interview-sources/practice.json"
# The structured brief of each problem (what to return, column by column, and the rules), kept
# apart from the generated case files so rebuilding them does not lose it (2026-11-26).
BRIEFS = Path(__file__).resolve().parents[2] / "datasets/interview_cases/briefs.json"
# Vietnamese titles and pattern lines of the problems whose generated case files carry English
# only (2026-12-02), kept apart for the same reason: {"cases": {id: {"title", "pattern"}}}.
TITLES_VI = Path(__file__).resolve().parents[2] / "datasets/interview_cases/titles_vi.json"
PRIVATE = frozenset(
    {
        "solution",
        "solutions",
        "explanation",
        "explanation_blocks",
        "hidden_tests",
        "reference_tests",
    }
)
SLOTS = threading.BoundedSemaphore(4)
# A run waits this long for a free slot before "busy" (2026-11-12: a class at once).
QUEUE_SECONDS = 5
MAX_ROWS = 200
FUNCTIONS = frozenset(
    {
        "COUNT",
        "SUM",
        "AVG",
        "MIN",
        "MAX",
        "ROUND",
        "ABS",
        "FLOOR",
        "CEIL",
        "CEILING",
        "COALESCE",
        "NULLIF",
        "CAST",
        "TRY_CAST",
        "CASE",
        "IF",
        "LOWER",
        "UPPER",
        "TRIM",
        "LENGTH",
        "SUBSTRING",
        "CONCAT",
        "ROW_NUMBER",
        "DENSE_RANK",
        "RANK",
        "LAG",
        "LEAD",
        "FIRST_VALUE",
        "LAST_VALUE",
        "DATEDIFF",
        "DATE_DIFF",
        "DATE_TRUNC",
        "TIMESTAMP_TRUNC",
        "EXTRACT",
        "DATE_ADD",
        "DATE_SUB",
        "GREATEST",
        "LEAST",
        "FILTER",
        "EXISTS",
        "AND",
        "OR",
        "NOT",
    }
)


@lru_cache(maxsize=4)
def load(
    local_stamps, briefs_stamp=None, expected_stamp=None, titles_stamp=None, catalog_stamp=None
):
    data = json.loads(CATALOG.read_text(encoding="utf-8"))
    for path, stamp in local_stamps:
        if stamp is None:
            continue
        local = json.loads(Path(path).read_text(encoding="utf-8"))["cases"]
        taken = {case["id"] for case in data["cases"]}
        data["cases"] = data["cases"] + [case for case in local if case["id"] not in taken]
    if briefs_stamp is not None:
        briefs = json.loads(BRIEFS.read_text(encoding="utf-8"))["briefs"]
        data["cases"] = [
            {**case, "brief": briefs[case["id"]]} if case["id"] in briefs else case
            for case in data["cases"]
        ]
    if titles_stamp is not None:
        names = json.loads(TITLES_VI.read_text(encoding="utf-8"))["cases"]

        def in_vietnamese(case):
            found = names.get(case["id"])
            if not found:
                return case
            extra = {"pattern_vi": found["pattern"]} if found.get("pattern") else {}
            title = {**case["title"], "vi": found["title"]} if found.get("title") else case["title"]
            return {**case, "title": title, **extra}

        data["cases"] = [in_vietnamese(case) for case in data["cases"]]
    if expected_stamp is not None:
        # The reference answers' outputs (interview_pg.setup): what every engine is graded on.
        outputs = json.loads(interview_pg.EXPECTED.read_text(encoding="utf-8"))["cases"]

        def current(case):
            found = outputs.get(case["id"])
            # Outputs of another answer or other rows (the case files changed after
            # interviews-init) do not apply: the problem keeps its own expected rows.
            if found and found.get("fingerprint") == interview_engines.fingerprint(
                case, data["tables"]
            ):
                return found
            return None

        merged = []
        for case in data["cases"]:
            found = current(case)
            merged.append(
                {
                    **case,
                    "expected": found["sample"],
                    "gradable": found["gradable"],
                    "runnable": True,
                    "reference_engine": found["engine"],
                    "reference_tests": found["tests"],
                }
                if found
                else case
            )
        data["cases"] = merged
    return data


def catalog():
    enabled = os.environ.get("CHALKLINE_LOCAL_INTERVIEWS", "1") != "0"
    stamps = []
    for path, on in ((ORIGINALS, True), (LOCAL_CASES, enabled), (LOCAL_PRACTICE, enabled)):
        try:
            stamps.append((str(path), path.stat().st_mtime_ns if on else None))
        except OSError:
            stamps.append((str(path), None))

    def stamp(path):
        try:
            return path.stat().st_mtime_ns
        except OSError:
            return None

    return load(
        tuple(stamps), stamp(BRIEFS), stamp(interview_pg.EXPECTED), stamp(TITLES_VI), stamp(CATALOG)
    )


def problem(case_id):
    found = next((item for item in catalog()["cases"] if item["id"] == case_id), None)
    if found is None:
        raise HTTPException(404, "Interview exercise not found")
    return found


def error_line(message, sql, own_text=False):
    """The line of the learner's own text a DuckDB message points at. Its `LINE n:` counts the
    text DuckDB ran, which may be the translated query, so the marked words are looked up in
    the learner's text; failing that, DuckDB's own number is kept."""
    found = re.search(r"LINE (\d+): ?(.*)\n( *)(\^+)", message)
    if not found:
        return None
    number, text, pad, carets = found.groups()
    if own_text:
        line = int(number)
        return line if line <= sql.count("\n") + 1 else None
    offset = len(pad) - len(f"LINE {number}: ")
    fragment = text[max(offset, 0) : max(offset, 0) + len(carets)].strip()
    if fragment:
        at = sql.lower().find(fragment.lower())
        if at >= 0:
            return sql.count("\n", 0, at) + 1
    line = int(number)
    return line if line <= sql.count("\n") + 1 else None


def query_error(message, sql, kind="duckdb"):
    """A query error the workspace can explain: DuckDB's whole message and the line."""
    return HTTPException(
        400,
        {
            "message": message[:600],
            "line": error_line(message, sql, own_text=kind == "parse"),
            "kind": kind,
        },
    )


def syntax_error(sql, error):
    """DuckDB's parser says where the text goes wrong in the learner's own lines; sqlglot's
    own position is the fallback when DuckDB reads the text."""
    try:
        duckdb.connect(config={"enable_external_access": "false"}).extract_statements(sql)
    except duckdb.Error as parsed:
        return query_error(str(parsed), sql, "parse")
    first = (getattr(error, "errors", None) or [{}])[0]
    return HTTPException(
        400,
        {
            "message": f"Parser Error: {first.get('description') or 'invalid SQL syntax'}",
            "line": first.get("line"),
            "kind": "parse",
        },
    )


def compile_query(sql, allowed, local=False):
    # Local study copies are written for PostgreSQL; read that dialect first and translate.
    statements = None
    failure = None
    for dialect in ("postgres", "duckdb") if local else ("duckdb",):
        try:
            statements = sqlglot.parse(sql, read=dialect)
            break
        except SqlglotError as error:
            failure = failure or error
            continue
    if statements is None:
        raise syntax_error(sql, failure)
    # A trailing `;` followed by a comment reads as an empty statement of its own.
    statements = [
        item for item in statements if item is not None and not isinstance(item, exp.Semicolon)
    ]
    if len(statements) != 1:
        raise HTTPException(400, "Run one read-only SELECT query")
    tree = interview_engines.checked_tree(statements[0], allowed)
    for function in tree.find_all(exp.Func):
        name = function.name if isinstance(function, exp.Anonymous) else function.sql_name()
        if name.lower().startswith(("read_", "glob", "sniff_")) or name.lower().endswith("_scan"):
            raise HTTPException(400, f"Function {name} is not available in this practice runner")
    for function in () if local else tree.find_all(exp.Func):
        name = function.name.upper() if isinstance(function, exp.Anonymous) else function.sql_name()
        if name not in FUNCTIONS:
            raise HTTPException(400, f"Function {name} is not available in this practice runner")
    return tree.sql(dialect="duckdb")


GRID_TYPES = {
    "BIGINT": "integer",
    "INTEGER": "integer",
    "DOUBLE": "decimal",
    "DATE": "date",
    "TIMESTAMP": "timestamp",
    "BOOLEAN": "boolean",
}
_step_engines: dict = {}


def steps_source(case_id, sql):
    """The case's sample tables as a step engine, kept per catalogue version, and the query
    as that engine reads it (local copies are written for PostgreSQL)."""
    from sqlstepper.engine import Engine, ParsedTable

    case = problem(case_id)
    if case.get("runnable") is False:
        raise HTTPException(400, "This problem has no runnable sample data")
    compiled = compile_query(sql, case["tables"], local=bool(case.get("source")))
    key = (case_id, id(catalog()))
    found = _step_engines.get(key)
    if found is None:
        local_tables = case.get("table_data") or {}
        tables = []
        for name in case["tables"]:
            table = local_tables.get(name) or catalog()["tables"][name]
            tables.append(
                ParsedTable(
                    name,
                    [column for column, _ in table["columns"]],
                    [[None if v is None else str(cell(v)) for v in row] for row in table["rows"]],
                    [
                        GRID_TYPES.get(kind.upper().split("(")[0], "text")
                        for _, kind in table["columns"]
                    ],
                )
            )
        found = Engine()
        found.load_tables(tables)
        if len(_step_engines) > 32:
            _step_engines.clear()
        _step_engines[key] = found
    return found, compiled if case.get("source") else sql


VARIANTS = (
    ("empty tables", lambda rows: []),
    ("one row per table", lambda rows: rows[:1]),
    ("duplicated rows", lambda rows: [row for row in rows for _ in range(2)]),
    ("reversed row order", lambda rows: rows[::-1]),
)


def sample_tables(case):
    local = case.get("table_data") or {}
    return {name: local.get(name) or catalog()["tables"][name] for name in case["tables"]}


def variant_tables(sample):
    """The generated edge cases of a problem without hidden tests: [(name, tables)], each
    one different from the sample and from the others."""
    found, seen = [], [sample]
    for name, change in VARIANTS:
        tables = {
            table: {**data, "rows": change(list(data["rows"]))} for table, data in sample.items()
        }
        if tables not in seen:
            seen.append(tables)
            found.append((name, tables))
    return found


def run_on(tables, compiled):
    """Run one compiled DuckDB query on fresh in-memory tables; (columns, rows, truncated)."""
    return ENGINES["duckdb"].run(tables, compiled)


_generated: dict = {}


def generated_tests(case):
    """Edge cases for a problem with one data set (spec 055): its sample tables emptied, cut
    to one row, doubled and reversed; each expected output is the reference solution's on
    that input, run on DuckDB. Only for a problem whose reference outputs were not computed
    (interviews-init not run). Built on first use and kept per catalogue version."""
    key = (case["id"], id(catalog()))
    if key in _generated:
        return _generated[key]
    tests = build_generated_tests(case)
    if len(_generated) > 256:
        _generated.clear()
    _generated[key] = tests
    return tests


def build_generated_tests(case):
    tests = []
    solution = case.get("solution")
    if solution and case.get("runnable", True) and case.get("gradable", True):
        compiled = compile_query(solution, case["tables"], local=bool(case.get("source")))
        for name, tables in variant_tables(sample_tables(case)):
            try:
                columns, rows, truncated = run_on(tables, compiled)
            except (duckdb.Error, HTTPException):
                continue
            if not truncated:
                tests.append(
                    {"name": name, "tables": tables, "expected": {"columns": columns, "rows": rows}}
                )
    return tests


def test_sets(case):
    """The hidden data sets a submission runs on: [{name, tables, expected}]."""
    if "reference_tests" in case:
        tables = dict(
            [(test["name"], test["tables"]) for test in case.get("hidden_tests") or ()]
            or variant_tables(sample_tables(case))
        )
        return [
            {"name": test["name"], "tables": tables[test["name"]], "expected": test["expected"]}
            for test in case["reference_tests"]
            if test["name"] in tables
        ]
    return case.get("hidden_tests") or generated_tests(case)


def hidden_results(case, compiled, engine, session, reveal=False):
    """Each hidden data set of a case: its name (what it tries: "empty table") and whether the
    query's output matches. Its data, the output and the expected rows stay on the server
    (2026-11-27, owner: hidden tests are for the learner to think out), unless the viewer
    opened them with chalk or solved the problem (spec 065): then they come as the sample does."""
    results = []
    for test in test_sets(case):
        found = {"name": test["name"]}
        if reveal:
            found.update(tables=test["tables"], expected=test["expected"])
        try:
            columns, rows, truncated = session.run(test["tables"], compiled)
            found.update(
                passed=not truncated and matches(columns, rows, test["expected"], case["ordered"]),
            )
            if reveal:
                found.update(columns=columns, rows=rows)
        except HTTPException as error:
            detail = error.detail
            found.update(
                passed=False,
                error=str(detail.get("message") if isinstance(detail, dict) else detail)[:600],
            )
        except Exception as error:  # noqa: BLE001 - an engine's own error fails this data set
            if engine.error(error, "") is None:
                raise
            found.update(passed=False, error=str(error).strip().split("\n")[0][:300])
        results.append(found)
    return results


def execute(case_id, sql, grade=False, engine_name="duckdb", reveal=False):
    return execute_case(problem(case_id), sql, grade, engine_name, reveal)


def execute_case(case, sql, grade=False, engine_name="duckdb", reveal=False, *, draft=False):
    if case.get("runnable") is False:
        raise HTTPException(400, "This problem has no runnable sample data")
    engine = ENGINES.get(engine_name)
    if engine is None:
        raise HTTPException(400, f"Unknown engine {engine_name}")
    # A problem may forbid a construct (sql-practice's `-- @forbid:`), as its own checker does:
    # SQL patterns, so they bind the SQL engines only.
    bare = re.sub(r"--.*", "", sql) if engine.name in interview_engines.SQL_ENGINES else ""
    for pattern in case.get("forbid") or () if bare else ():
        if re.search(pattern, bare, flags=re.IGNORECASE):
            raise HTTPException(400, f"This problem forbids the pattern /{pattern}/")
    compiled = engine.compile(sql, case)
    if not SLOTS.acquire(timeout=QUEUE_SECONDS):
        raise HTTPException(429, "Runner is busy. Please try again shortly.")
    started = time.monotonic()
    try:
        with (
            engine.session(draft=True) if draft and engine.name == "postgres" else engine.session()
        ) as session:
            sample = sample_tables(case)
            grading = grade and case.get("gradable", True)
            if hasattr(session, "prefetch"):  # one sandboxed process for every data set
                session.entry = interview_engines.entry_name(case)
                session.prefetch(
                    [sample] + ([test["tables"] for test in test_sets(case)] if grading else []),
                    compiled,
                )
            columns, rows, truncated = session.run(sample, compiled)
            result = {
                "engine": engine.name,
                "columns": columns,
                "rows": rows,
                "truncated": truncated,
            }
            if getattr(session, "stdout", ""):
                result["stdout"] = session.stdout
            if not grading and grade is False and case.get("gradable", True):
                # Run (2026-11-27), as LeetCode's: the example case is checked too, no more.
                result["sample_passed"] = not truncated and matches(
                    columns, rows, case["expected"], case["ordered"]
                )
            if grading:
                correct = not truncated and matches(
                    columns, rows, case["expected"], case["ordered"]
                )
                result["sample_passed"] = correct
                # Every hidden data set runs, even when the sample misses, so the count is whole.
                hidden = hidden_results(case, compiled, engine, session, reveal)
                if hidden:
                    result["hidden"] = hidden
                    correct = correct and all(item["passed"] for item in result["hidden"])
                result["verdict"] = "correct" if correct else "incorrect"
        result["elapsed_ms"] = round((time.monotonic() - started) * 1000)
        return result
    except HTTPException:
        raise
    except Exception as error:  # noqa: BLE001 - mapped by the engine, or not ours to hide
        mapped = engine.error(error, sql)
        if mapped is None:
            raise
        raise mapped from error
    finally:
        SLOTS.release()


def plan(case_id, sql, engine_name="duckdb"):
    """The engine's query plan on the sample tables (2026-12-02): SQL engines only."""
    case = problem(case_id)
    if case.get("runnable") is False:
        raise HTTPException(400, "This problem has no runnable sample data")
    engine = ENGINES.get(engine_name)
    if engine is None or engine.name not in interview_engines.SQL_ENGINES | {"pyspark"}:
        raise HTTPException(400, "A query plan is shown for SQL engines and PySpark")
    compiled = engine.compile(sql, case)
    if not SLOTS.acquire(timeout=QUEUE_SECONDS):
        raise HTTPException(429, "Runner is busy. Please try again shortly.")
    try:
        with engine.session() as session:
            session.entry = interview_engines.entry_name(case)
            nodes = session.explain(sample_tables(case), compiled)
        return {"engine": engine.name, "label": engine.label, "nodes": nodes}
    except HTTPException:
        raise
    except Exception as error:  # noqa: BLE001 - mapped by the engine, or not ours to hide
        mapped = engine.error(error, sql)
        if mapped is None:
            raise
        raise mapped from error
    finally:
        SLOTS.release()


PANDAS_TYPES = {
    "BIGINT": "int64",
    "INTEGER": "int64",
    "DOUBLE": "float64",
    "VARCHAR": "str",
    "DATE": "datetime64[ns]",
    "TIMESTAMP": "datetime64[ns]",
    "BOOLEAN": "bool",
}
SPARK_TYPES = {
    "BIGINT": "bigint",
    "INTEGER": "int",
    "DOUBLE": "double",
    "VARCHAR": "string",
    "DATE": "date",
    "TIMESTAMP": "timestamp",
    "BOOLEAN": "boolean",
}


def engine_types(case):
    """Each sample table's column types as each engine other than DuckDB loads them."""
    tables = sample_tables(case) if case.get("tables") else {}

    def mapped(types, table):
        return [types.get(kind.upper().split("(")[0], kind.lower()) for _, kind in table["columns"]]

    return {
        "postgres": {name: interview_pg.column_types(table) for name, table in tables.items()},
        "pandas": {name: mapped(PANDAS_TYPES, table) for name, table in tables.items()},
        "pyspark": {name: mapped(SPARK_TYPES, table) for name, table in tables.items()},
        "sqlite": {
            name: [interview_engines.sqlite_type(kind) for _, kind in table["columns"]]
            for name, table in tables.items()
        },
    }


# What a locked problem shows in the library (spec 063): what it is, not what it asks.
LOCKED_KEYS = ("id", "title", "difficulty", "topic", "pattern", "minutes", "source", "published_at")


def locked(case: dict, request: Request) -> bool:
    return access.interview_is_premium(case) and not premium_api.allowed(request)


def require_case(case: dict, request: Request) -> None:
    if access.interview_is_premium(case):
        premium_api.require_premium(request)


@router.get("")
def list_cases(request: Request):
    data = catalog()
    open_all = premium_api.allowed(request)
    cases = []
    for case in data["cases"]:
        is_premium = access.interview_is_premium(case)
        if is_premium and not open_all:
            cases.append(
                {key: case[key] for key in LOCKED_KEYS if key in case}
                | {"premium": True, "locked": True}
            )
            continue
        cases.append(
            {
                **{key: value for key, value in case.items() if key not in PRIVATE},
                "answer_engines": list(case.get("solutions", {})),
                "engine_types": engine_types(case),
                # The function a pandas or PySpark answer defines (LeetCode's shape).
                "entry": interview_engines.entry_name(case),
                "premium": is_premium,
            }
        )
    body = {
        "schema_version": 1,
        "authorship": data["authorship"],
        "tables": data["tables"],
        "cases": cases,
        # Code suggestions in the workspace are Premium (spec 063).
        "suggestions": open_all or not access.suggestions_are_premium(),
        # What the learner can answer with; every problem is graded the same on each.
        "engines": [
            {"name": engine.name, "label": engine.label, "available": engine.available()}
            for engine in (ENGINES[name] for name in interview_engines.OFFERED)
        ],
    }
    # It differs by viewer now: never kept by a shared cache.
    return JSONResponse(body, headers={"Cache-Control": "private, no-store"})


@router.get("/count")
def count_cases():
    """How many problems the catalogue holds, for the Home card, without the 600 KB list."""
    return {"count": len(catalog()["cases"])}


@router.get("/{case_id}/solution")
def solution(case_id: str, request: Request):
    case = problem(case_id)
    require_case(case, request)
    if not rewards.opened(premium_api.viewer(request), case_id, "solution"):
        raise HTTPException(
            402, {"needs": "chalk", "what": "solution", "cost": rewards.PRICES["solution"]}
        )
    return {
        "sql": case["solution"],
        "solutions": case.get("solutions", {}),
        "explanation": case["explanation"],
        "blocks": case.get("explanation_blocks"),
    }


class QueryIn(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    sql: str = Field(min_length=1, max_length=16_384)
    grade: bool = False
    engine: str = Field(default="duckdb", pattern=r"^[a-z]{1,16}$")


@router.post("/{case_id}/run")
async def run(case_id: str, request: Request):
    raw = bytearray()
    async for chunk in request.stream():
        if len(raw) + len(chunk) > 32_768:
            raise HTTPException(413, "Request exceeds 32 KiB")
        raw.extend(chunk)
    try:
        body = QueryIn.model_validate_json(bytes(raw))
    except ValidationError as error:
        raise HTTPException(
            422, "Send SQL text, an optional grade boolean and an optional engine"
        ) from error
    case = problem(case_id)
    require_case(case, request)
    viewer = premium_api.viewer(request)
    reveal = body.grade and rewards.opened(viewer, case_id, "hidden")
    result = await run_in_threadpool(execute, case_id, body.sql, body.grade, body.engine, reveal)
    if result.get("verdict") == "correct":
        # Spec 065: the first correct submit earns XP and chalk, once per problem.
        result["earned"] = rewards.solved_interview(
            viewer, "sql-interview", case_id, case.get("difficulty", "Medium")
        )
        rewards.solved_with(viewer, case_id, body.engine)
    return JSONResponse(result, headers={"Cache-Control": "no-store"})


class PlanIn(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    sql: str = Field(min_length=1, max_length=16_384)
    engine: str = Field(default="duckdb", pattern=r"^[a-z]{1,16}$")


@router.post("/{case_id}/plan")
async def query_plan(case_id: str, request: Request):
    raw = await request.body()
    if len(raw) > 32_768:
        raise HTTPException(413, "Request exceeds 32 KiB")
    try:
        body = PlanIn.model_validate_json(raw)
    except ValidationError as error:
        raise HTTPException(422, "Send SQL text and an optional engine") from error
    require_case(problem(case_id), request)
    result = await run_in_threadpool(plan, case_id, body.sql, body.engine)
    return JSONResponse(result, headers={"Cache-Control": "no-store"})
