"""Original interview practice: isolated, resource-bounded read-only DuckDB queries."""

import datetime as dt
import decimal
import json
import math
import os
import re
import threading
import time
from collections import Counter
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

router = APIRouter(prefix="/api/interviews", tags=["interviews"])
CATALOG = Path(__file__).resolve().parents[2] / "datasets/interview_cases/catalog.json"
# Personal study copies of third-party questions (scripts/build_local_interview_sources.py).
# Git ignored, so the file exists only on the machine that crawled it; "0" turns it off.
LOCAL_CASES = Path(__file__).resolve().parents[2] / ".local/interview-sources/cases.json"
# The owner's own problem set (scripts/build_practice_interview_sources.py), also git ignored.
LOCAL_PRACTICE = Path(__file__).resolve().parents[2] / ".local/interview-sources/practice.json"
PRIVATE = frozenset({"solution", "explanation", "explanation_blocks", "hidden_tests"})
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
def load(local_stamps):
    data = json.loads(CATALOG.read_text())
    for path, stamp in local_stamps:
        if stamp is None:
            continue
        local = json.loads(Path(path).read_text(encoding="utf-8"))["cases"]
        taken = {case["id"] for case in data["cases"]}
        data["cases"] = data["cases"] + [case for case in local if case["id"] not in taken]
    return data


def catalog():
    enabled = os.environ.get("CHALKLINE_LOCAL_INTERVIEWS", "1") != "0"
    stamps = []
    for path in (LOCAL_CASES, LOCAL_PRACTICE):
        try:
            stamps.append((str(path), path.stat().st_mtime_ns if enabled else None))
        except OSError:
            stamps.append((str(path), None))
    return load(tuple(stamps))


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
    if len(statements) != 1 or not isinstance(statements[0], exp.Query):
        raise HTTPException(400, "Run one read-only SELECT query")
    tree = statements[0]
    if any(
        isinstance(
            node, (exp.Into, exp.Insert, exp.Update, exp.Delete, exp.Create, exp.Drop, exp.Command)
        )
        for node in tree.walk()
    ):
        raise HTTPException(400, "Only read-only queries are available")
    ctes = {cte.alias_or_name.lower() for cte in tree.find_all(exp.CTE)}
    for table in tree.find_all(exp.Table):
        if (
            not isinstance(table.this, exp.Identifier)
            or table.catalog
            or table.db
            or table.name.lower() not in set(allowed) | ctes
        ):
            raise HTTPException(400, "Query only the tables shown in this exercise")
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


def cell(value):
    if isinstance(value, dt.datetime):
        return value.isoformat(sep=" ")
    if isinstance(value, (dt.date, dt.time)):
        return value.isoformat()
    if isinstance(value, dt.timedelta):
        return str(value)
    if isinstance(value, decimal.Decimal):
        return float(value)
    if isinstance(value, float) and not math.isfinite(value):
        return str(value)
    if isinstance(value, (list, tuple, dict)):
        return json.dumps(value, default=str)
    return value


def value_key(value):
    if value is None:
        return ("null",)
    if isinstance(value, bool):
        return ("bool", value)
    if isinstance(value, (int, float)):
        return ("number", decimal.Decimal(str(value)).normalize())
    return ("text", str(value))


def matches(columns, rows, expected, ordered):
    if [value.lower() for value in columns] != [value.lower() for value in expected["columns"]]:
        return False
    actual_keys = [tuple(value_key(value) for value in row) for row in rows]
    expected_keys = [tuple(value_key(value) for value in row) for row in expected["rows"]]
    return (
        actual_keys == expected_keys if ordered else Counter(actual_keys) == Counter(expected_keys)
    )


def run_on(tables, compiled):
    """Run one compiled query on fresh in-memory tables; (columns, rows, truncated)."""
    connection = duckdb.connect(
        config={
            "enable_external_access": "false",
            "memory_limit": "64MB",
            "threads": "1",
            "max_temp_directory_size": "0B",
            "autoload_known_extensions": "false",
            "autoinstall_known_extensions": "false",
        }
    )
    timer = None
    try:
        for name, table in tables.items():
            columns = ", ".join(f'"{key}" {kind}' for key, kind in table["columns"])
            connection.execute(f'CREATE TABLE "{name}" ({columns})')
            slots = ", ".join("?" for _ in table["columns"])
            if table["rows"]:
                connection.executemany(f'INSERT INTO "{name}" VALUES ({slots})', table["rows"])
        timer = threading.Timer(2, connection.interrupt)
        timer.start()
        cursor = connection.execute(compiled)
        columns = [item[0] for item in cursor.description]
        if len(columns) > 64:
            raise HTTPException(400, "Result exceeds 64 columns")
        fetched = cursor.fetchmany(MAX_ROWS + 1)
        rows, size, truncated = [], 0, len(fetched) > MAX_ROWS
        for row in fetched[:MAX_ROWS]:
            encoded = [cell(value) for value in row]
            size += len(json.dumps(encoded, ensure_ascii=False).encode())
            if size > 262_144:
                truncated = True
                break
            rows.append(encoded)
        return columns, rows, truncated
    finally:
        if timer:
            timer.cancel()
            timer.join()
        connection.close()


_generated: dict = {}
VARIANTS = (
    ("empty tables", lambda rows: []),
    ("one row per table", lambda rows: rows[:1]),
    ("duplicated rows", lambda rows: [row for row in rows for _ in range(2)]),
    ("reversed row order", lambda rows: rows[::-1]),
)


def generated_tests(case):
    """Edge cases for a problem with one data set (spec 055): its sample tables emptied, cut
    to one row, doubled and reversed; each expected output is the reference solution's on
    that input. Built on first use and kept per catalogue version."""
    key = (case["id"], id(catalog()))
    if key in _generated:
        return _generated[key]
    tests = []
    solution = case.get("solution")
    if solution and case.get("runnable", True) and case.get("gradable", True):
        local = case.get("table_data") or {}
        sample = {name: local.get(name) or catalog()["tables"][name] for name in case["tables"]}
        compiled = compile_query(solution, case["tables"], local=bool(case.get("source")))
        seen = [sample]
        for name, change in VARIANTS:
            tables = {
                table: {**data, "rows": change(list(data["rows"]))}
                for table, data in sample.items()
            }
            if tables in seen:
                continue
            try:
                columns, rows, truncated = run_on(tables, compiled)
            except (duckdb.Error, HTTPException):
                continue
            if truncated:
                continue
            seen.append(tables)
            tests.append(
                {"name": name, "tables": tables, "expected": {"columns": columns, "rows": rows}}
            )
    if len(_generated) > 256:
        _generated.clear()
    _generated[key] = tests
    return tests


def hidden_results(case, compiled):
    """Each hidden data set of a case: its name, whether the query's output matches, and
    (a local study copy only) its input, output and expected rows so a miss can be read."""
    results = []
    for test in case.get("hidden_tests") or generated_tests(case):
        found = {"name": test["name"], "tables": test["tables"], "expected": test["expected"]}
        try:
            columns, rows, truncated = run_on(test["tables"], compiled)
            found.update(
                columns=columns,
                rows=rows,
                passed=not truncated and matches(columns, rows, test["expected"], case["ordered"]),
            )
        except duckdb.InterruptException:
            found.update(passed=False, error="Query exceeded the two-second time limit")
        except duckdb.Error as error:
            found.update(passed=False, error=str(error).split("\n")[0][:300])
        except HTTPException as error:
            found.update(passed=False, error=str(error.detail))
        results.append(found)
    return results


def execute(case_id, sql, grade=False):
    case = problem(case_id)
    if case.get("runnable") is False:
        raise HTTPException(400, "This problem has no runnable sample data")
    local_tables = case.get("table_data") or {}
    # A problem may forbid a construct (sql-practice's `-- @forbid:`), as its own checker does.
    bare = re.sub(r"--.*", "", sql)
    for pattern in case.get("forbid") or ():
        if re.search(pattern, bare, flags=re.IGNORECASE):
            raise HTTPException(400, f"This problem forbids the pattern /{pattern}/")
    compiled = compile_query(sql, case["tables"], local=bool(case.get("source")))
    if not SLOTS.acquire(timeout=QUEUE_SECONDS):
        raise HTTPException(429, "Runner is busy. Please try again shortly.")
    started = time.monotonic()
    try:
        tables = {
            name: local_tables.get(name) or catalog()["tables"][name] for name in case["tables"]
        }
        columns, rows, truncated = run_on(tables, compiled)
        result = {
            "engine": "duckdb",
            "columns": columns,
            "rows": rows,
            "truncated": truncated,
        }
        if grade and case.get("gradable", True):
            correct = not truncated and matches(columns, rows, case["expected"], case["ordered"])
            result["sample_passed"] = correct
            # Every hidden data set runs, even when the sample misses, so the count is whole.
            hidden = hidden_results(case, compiled)
            if hidden:
                result["hidden"] = hidden
                correct = correct and all(item["passed"] for item in result["hidden"])
            result["verdict"] = "correct" if correct else "incorrect"
        result["elapsed_ms"] = round((time.monotonic() - started) * 1000)
        return result
    except duckdb.InterruptException as error:
        raise HTTPException(408, "Query exceeded the two-second time limit") from error
    except duckdb.Error as error:
        raise query_error(str(error), sql) from error
    finally:
        SLOTS.release()


@router.get("")
def list_cases():
    data = catalog()
    return {
        "schema_version": 1,
        "authorship": data["authorship"],
        "tables": data["tables"],
        "cases": [
            {key: value for key, value in case.items() if key not in PRIVATE}
            for case in data["cases"]
        ],
    }


@router.get("/count")
def count_cases():
    """How many problems the catalogue holds, for the Home card, without the 600 KB list."""
    return {"count": len(catalog()["cases"])}


@router.get("/{case_id}/solution")
def solution(case_id: str):
    case = problem(case_id)
    return {
        "sql": case["solution"],
        "explanation": case["explanation"],
        "blocks": case.get("explanation_blocks"),
    }


class QueryIn(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    sql: str = Field(min_length=1, max_length=16_384)
    grade: bool = False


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
        raise HTTPException(422, "Send SQL text and an optional grade boolean") from error
    result = await run_in_threadpool(execute, case_id, body.sql, body.grade)
    return JSONResponse(result, headers={"Cache-Control": "no-store"})
