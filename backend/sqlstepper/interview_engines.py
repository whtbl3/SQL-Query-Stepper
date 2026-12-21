"""The engines an interview problem can be solved with (2026-11-26).

Every problem is graded against one set of expected outputs, computed once by running its
reference answer on the engine it was written for (`reference_engine`: PostgreSQL for the
imported and sql-practice problems, DuckDB for the committed catalogue). The learner may
answer with any engine here; outputs are compared after the same normalisation, numbers to
six decimal places, so 84576.53 from NUMERIC and 84576.52999999997 from DOUBLE agree.

An engine is: `name`, `label`, `available()`, `compile(code, case)` (reject what it must not
run, return what it will run) and `session()`, a context manager whose value runs compiled
code on a data set: `run(tables, compiled) -> (columns, rows, truncated)`. A dataframe engine
(pandas, PySpark) is another entry in ENGINES with the same shape.
"""

import contextlib
import datetime as dt
import decimal
import json
import math
import re
from collections import Counter

import duckdb
import psycopg2
import psycopg2.errors
import sqlglot
from fastapi import HTTPException
from sqlglot import exp
from sqlglot.errors import SqlglotError

from sqlstepper import interview_pg

MAX_ROWS = 200
MAX_COLUMNS = 64
MAX_BYTES = 262_144
SIX_PLACES = decimal.Decimal("0.000001")
NUMERIC_TEXT = re.compile(r"^-?\d+(\.\d+)?$")
MIDNIGHT = re.compile(r"^\d{4}-\d{2}-\d{2}[ T]00:00:00(\.0+)?$")


def cell(value):
    """One output value as JSON: dates as ISO text, NUMERIC as float, UTC for zoned times."""
    if isinstance(value, dt.datetime):
        if value.tzinfo is not None:
            value = value.astimezone(dt.UTC).replace(tzinfo=None)
        return value.isoformat(sep=" ")
    if isinstance(value, (dt.date, dt.time)):
        return value.isoformat()
    if isinstance(value, dt.timedelta):
        return str(value)
    if isinstance(value, decimal.Decimal):
        value = float(value)
    if isinstance(value, float) and not math.isfinite(value):
        return str(value)
    if isinstance(value, (list, tuple, dict)):
        return json.dumps(value, default=str)
    return value


def value_key(value):
    if value is None:
        return ("null",)
    if isinstance(value, bool):  # SQLite has no booleans: TRUE is 1 there
        value = int(value)
    if isinstance(value, (int, float)):
        number = decimal.Decimal(str(value))
        # A number too large for six places is compared whole.
        with contextlib.suppress(decimal.InvalidOperation):
            number = number.quantize(SIX_PLACES)
        return ("number", number.normalize() + 0)  # + 0 turns -0 into 0
    # Digits as text equal the number, as the workspace compares them: '333' from CONCAT on
    # one engine is 333 from arithmetic on another.
    if isinstance(value, str) and NUMERIC_TEXT.match(value):
        return value_key(float(value) if "." in value else int(value))
    # A date at midnight is that date: pandas has datetime64 where SQL has DATE.
    if isinstance(value, str) and MIDNIGHT.match(value):
        return ("text", value[:10])
    return ("text", str(value))


def matches(columns, rows, expected, ordered):
    if [value.lower() for value in columns] != [value.lower() for value in expected["columns"]]:
        return False
    actual_keys = [tuple(value_key(value) for value in row) for row in rows]
    expected_keys = [tuple(value_key(value) for value in row) for row in expected["rows"]]
    return (
        actual_keys == expected_keys if ordered else Counter(actual_keys) == Counter(expected_keys)
    )


def bounded(columns, fetched):
    """Rows as JSON values, cut at MAX_ROWS or MAX_BYTES; (rows, truncated)."""
    if len(columns) > MAX_COLUMNS:
        raise HTTPException(400, f"Result exceeds {MAX_COLUMNS} columns")
    rows, size, truncated = [], 0, len(fetched) > MAX_ROWS
    for row in fetched[:MAX_ROWS]:
        encoded = [cell(value) for value in row]
        size += len(json.dumps(encoded, ensure_ascii=False).encode())
        if size > MAX_BYTES:
            return rows, True
        rows.append(encoded)
    return rows, truncated


def checked_tree(tree, allowed):
    """One read-only query over the problem's own tables and its CTEs."""
    if not isinstance(tree, exp.Query):
        raise HTTPException(400, "Run one read-only SELECT query")
    if any(
        isinstance(
            node, (exp.Into, exp.Insert, exp.Update, exp.Delete, exp.Create, exp.Drop, exp.Command)
        )
        for node in tree.walk()
    ):
        raise HTTPException(400, "Only read-only queries are available")
    ctes = {cte.alias_or_name.lower() for cte in tree.find_all(exp.CTE)}
    for table in tree.find_all(exp.Table):
        if isinstance(table.this, exp.Func) and not (table.catalog or table.db):
            continue  # a set-returning function, generate_series(...) AS m: checked below
        if (
            not isinstance(table.this, exp.Identifier)
            or table.catalog
            or table.db
            or table.name.lower() not in set(allowed) | ctes
        ):
            raise HTTPException(400, "Query only the tables shown in this exercise")
    return tree


# --- DuckDB --------------------------------------------------------------------------------


class DuckDB:
    name = "duckdb"
    label = "DuckDB"

    def available(self):
        return True

    def compile(self, code, case):
        from sqlstepper import interview_api

        return interview_api.compile_query(code, case["tables"], local=bool(case.get("source")))

    @contextlib.contextmanager
    def session(self):
        yield self

    @staticmethod
    def _loaded(tables):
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
        try:
            for name, table in tables.items():
                columns = ", ".join(f'"{key}" {kind}' for key, kind in table["columns"])
                connection.execute(f'CREATE TABLE "{name}" ({columns})')
                slots = ", ".join("?" for _ in table["columns"])
                if table["rows"]:
                    connection.executemany(f'INSERT INTO "{name}" VALUES ({slots})', table["rows"])
        except Exception:
            connection.close()
            raise
        return connection

    def explain(self, tables, compiled):
        """DuckDB's plan for the query on these tables, as plan nodes (not run)."""
        import json

        connection = self._loaded(tables)
        try:
            found = connection.execute(f"EXPLAIN (FORMAT JSON) {compiled}").fetchall()
            return [_duck_node(node) for node in json.loads(found[0][1])]
        finally:
            connection.close()

    def run(self, tables, compiled):
        """Fresh in-memory tables for each run; (columns, rows, truncated)."""
        import threading

        connection = self._loaded(tables)
        timer = None
        try:
            timer = threading.Timer(2, connection.interrupt)
            timer.start()
            cursor = connection.execute(compiled)
            columns = [item[0] for item in cursor.description]
            rows, truncated = bounded(columns, cursor.fetchmany(MAX_ROWS + 1))
            return columns, rows, truncated
        except duckdb.InterruptException as error:
            raise HTTPException(408, "Query exceeded the two-second time limit") from error
        finally:
            if timer:
                timer.cancel()
                timer.join()
            connection.close()

    def error(self, error, code):
        from sqlstepper import interview_api

        if isinstance(error, duckdb.Error):
            return interview_api.query_error(str(error), code)
        return None


# --- PostgreSQL ----------------------------------------------------------------------------

# Functions that run SQL text or read outside the data set; the role's grants already stop
# most of them, these stop reading another problem's hidden data through a string.
PG_DENIED_PREFIXES = (
    "pg_",
    "lo_",
    "dblink",
    "query_to_",
    "table_to_",
    "cursor_to_",
    "schema_to_",
    "database_to_",
    "xpath",
)
PG_DENIED = frozenset({"set_config", "current_setting", "txid_current", "version"})


class Postgres:
    name = "postgres"
    label = "PostgreSQL"

    def available(self):
        try:
            interview_pg.options()
            return True
        except interview_pg.Unavailable:
            return False

    def compile(self, code, case):
        try:
            statements = sqlglot.parse(code, read="postgres")
        except SqlglotError as error:
            first = (getattr(error, "errors", None) or [{}])[0]
            raise HTTPException(
                400,
                {
                    "message": "Syntax error: "
                    + (first.get("description") or "the query could not be read"),
                    "line": first.get("line"),
                    "kind": "parse",
                },
            ) from error
        # A trailing `;` followed by a comment reads as an empty statement of its own.
        statements = [
            item for item in statements if item is not None and not isinstance(item, exp.Semicolon)
        ]
        if len(statements) != 1:
            raise HTTPException(400, "Run one read-only SELECT query")
        tree = checked_tree(statements[0], case["tables"])
        for function in tree.find_all(exp.Func):
            name = (
                function.name if isinstance(function, exp.Anonymous) else function.sql_name()
            ).lower()
            if name in PG_DENIED or name.startswith(PG_DENIED_PREFIXES):
                raise HTTPException(400, f"Function {name} is not available in this practice")
        # What runs is the checked tree, written back as PostgreSQL: one statement, always.
        return tree.sql(dialect="postgres")

    @contextlib.contextmanager
    def session(self, *, draft=False):
        try:
            connection = interview_pg.connect()
        except interview_pg.Unavailable as error:
            raise HTTPException(503, "PostgreSQL is not available right now") from error
        try:
            yield _PgSession(connection, draft=draft)
        finally:
            connection.close()

    def error(self, error, code):
        if isinstance(error, psycopg2.errors.QueryCanceled):
            return HTTPException(408, "Query exceeded the two-second time limit")
        if isinstance(error, psycopg2.errors.UndefinedTable) and "iv_" in str(error):
            return HTTPException(503, "This problem's PostgreSQL data is not loaded yet")
        if isinstance(error, psycopg2.Error):
            message = (error.pgerror or str(error)).strip()
            return HTTPException(
                400,
                {"message": message[:600], "line": _pg_line(message, code), "kind": "postgres"},
            )
        return None


class _PgSession:
    def __init__(self, connection, *, draft=False):
        self.connection = connection
        self.draft = draft

    def run(self, tables, compiled):
        if self.draft:
            columns, fetched = interview_pg.run_draft(
                self.connection, tables, compiled, MAX_ROWS + 1
            )
        else:
            columns, fetched = interview_pg.run(
                self.connection, interview_pg.schema_of(tables), compiled, MAX_ROWS + 1
            )
        rows, truncated = bounded(columns, fetched)
        return columns, rows, truncated

    def explain(self, tables, compiled):
        """PostgreSQL's plan, run with ANALYZE (rolled back, under the same time limit) so
        each node carries the rows it really produced beside the planner's estimate."""
        _, fetched = interview_pg.run(
            self.connection,
            interview_pg.schema_of(tables),
            f"EXPLAIN (ANALYZE, COSTS, TIMING OFF, FORMAT JSON) {compiled}",
            1,
        )
        document = fetched[0][0]
        if isinstance(document, str):
            import json

            document = json.loads(document)
        return [_pg_node(document[0]["Plan"])]


def _pg_line(message, code):
    """PostgreSQL quotes the text near the error (`at or near "x"`); find it in the learner's
    own lines, since what ran is the re-written query."""
    found = re.search(r'at or near "([^"]+)"', message)
    if not found:
        return None
    at = code.lower().find(found.group(1).lower())
    return code.count("\n", 0, at) + 1 if at >= 0 else None


# --- SQLite ------------------------------------------------------------------------------

SQLITE_TYPES = {
    "BIGINT": "INTEGER",
    "INTEGER": "INTEGER",
    "BOOLEAN": "INTEGER",
    "DOUBLE": "REAL",
    "DECIMAL": "REAL",
    "VARCHAR": "TEXT",
    "DATE": "TEXT",  # SQLite keeps dates as ISO text: '2024-01-15'
    "TIMESTAMP": "TEXT",
}
SQLITE_SECONDS = 2.0


def sqlite_type(kind):
    return SQLITE_TYPES.get(kind.upper().split("(")[0].strip(), "TEXT")


class SQLite:
    """Real SQLite (Python's sqlite3), not a translation: its integer division, case-blind
    LIKE, julianday() and date modifiers behave as SQLite's do (2026-11-26). The learner's
    text runs as written. SQLite's own authorizer allows reading the problem's tables and
    nothing else (no writes, ATTACH, PRAGMA or sqlite_master); the connection is query-only
    once loaded; a progress handler stops it after two seconds; one statement per run."""

    name = "sqlite"
    label = "SQLite"

    def available(self):
        return True

    def compile(self, code, case):
        if len(code) > 16_384:
            raise HTTPException(400, "The query exceeds 16 KiB")
        if not code.strip():
            raise HTTPException(400, "Write a query first")
        return code

    @contextlib.contextmanager
    def session(self):
        yield self

    def explain(self, tables, compiled):
        """SQLite's EXPLAIN QUERY PLAN rows, nested by their parent ids."""
        connection = self._loaded(tables)
        try:
            found = connection.execute(f"EXPLAIN QUERY PLAN {compiled}").fetchall()
        finally:
            connection.close()
        nodes = {0: {"children": []}}
        for node_id, parent, _unused, detail in found:
            node = _plan_node(detail, [], children=[])
            nodes[node_id] = node
            nodes.get(parent, nodes[0])["children"].append(node)
        return nodes[0]["children"]

    def run(self, tables, compiled):
        connection = self._loaded(tables)
        try:
            cursor = connection.execute(compiled)
            if cursor.description is None:
                raise HTTPException(400, "Run one read-only SELECT query")
            columns = [item[0] for item in cursor.description]
            rows, truncated = bounded(columns, cursor.fetchmany(MAX_ROWS + 1))
            return columns, rows, truncated
        finally:
            connection.close()

    @staticmethod
    def _loaded(tables):
        import sqlite3
        import time

        connection = sqlite3.connect(":memory:", isolation_level=None, check_same_thread=False)
        try:
            for name, table in tables.items():
                columns = ", ".join(
                    f'"{key}" {sqlite_type(kind)}' for key, kind in table["columns"]
                )
                connection.execute(f'CREATE TABLE "{name}" ({columns})')
                if table["rows"]:
                    slots = ", ".join("?" for _ in table["columns"])
                    connection.executemany(
                        f'INSERT INTO "{name}" VALUES ({slots})',
                        [
                            [int(v) if isinstance(v, bool) else v for v in row]
                            for row in table["rows"]
                        ],
                    )
            connection.execute("PRAGMA query_only = ON")
            connection.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, 1_000_000)
            connection.setlimit(sqlite3.SQLITE_LIMIT_ATTACHED, 0)
            allowed = {name.lower() for name in tables}

            def authorize(action, first, _second, database, _inner):
                if action in (sqlite3.SQLITE_SELECT, sqlite3.SQLITE_RECURSIVE):
                    return sqlite3.SQLITE_OK
                if action == sqlite3.SQLITE_FUNCTION:
                    return sqlite3.SQLITE_OK
                if action == sqlite3.SQLITE_READ:
                    table = (first or "").lower()
                    # A CTE, or a table read for its rows only (COUNT(*)), comes with no
                    # database; SQLite's own tables never pass.
                    if table in allowed and database in ("main", None):
                        return sqlite3.SQLITE_OK
                    if database is None and not table.startswith("sqlite_"):
                        return sqlite3.SQLITE_OK
                return sqlite3.SQLITE_DENY

            connection.set_authorizer(authorize)
            deadline = time.monotonic() + SQLITE_SECONDS
            connection.set_progress_handler(lambda: int(time.monotonic() > deadline), 5_000)
        except Exception:
            connection.close()
            raise
        return connection

    def error(self, error, code):
        import sqlite3

        if not isinstance(error, (sqlite3.Error, sqlite3.Warning)):
            return None
        message = str(error)
        if "interrupted" in message:
            return HTTPException(408, "Query exceeded the two-second time limit")
        if "not authorized" in message:
            message = "Only reading this problem's tables is allowed (not authorized)"
        elif "one statement at a time" in message:
            message = "Run one SELECT statement at a time"
        found = re.search(r'near "([^"]+)"', message)
        at = code.lower().find(found.group(1).lower()) if found else -1
        line = code.count("\n", 0, at) + 1 if at >= 0 else None
        return HTTPException(400, {"message": message[:600], "line": line, "kind": "sqlite"})


# --- pandas and PySpark (the real client over LakeSail's Sail), in the Python sandbox ----

DF_SITE = interview_pg.ROOT / ".local/df-sandbox/site"
DF_SITE_INSIDE = "/opt/chalkline-df"
DF_LIMITS = dict(cpu=10, memory=2 * 1024**3, output=4 * 1024**2, wall=15.0, threads=96)


class DataFrames:
    """An engine whose answer is Python: every table is a DataFrame under its own name and
    the answer is assigned to `result`. All of a submission's data sets run in one sandboxed
    process (df_harness.py), so pandas or Spark loads once."""

    def __init__(self, name, label):
        self.name, self.label = name, label

    def available(self):
        from sqlstepper import python_runner

        if not DF_SITE.is_dir():
            return False
        try:
            python_runner.interpreter()
            if python_runner.mode() == "bwrap":
                python_runner.bwrap()
        except python_runner.SandboxUnavailable:
            return False
        return True

    def compile(self, code, case):
        import ast

        if len(code) > 16_384:
            raise HTTPException(400, "The answer exceeds 16 KiB")
        try:
            ast.parse(code, filename="solution.py")
        except SyntaxError as error:
            raise HTTPException(
                400,
                {
                    "message": f"SyntaxError: {error.msg} (line {error.lineno})",
                    "line": error.lineno,
                    "kind": "python",
                },
            ) from error
        return code

    @contextlib.contextmanager
    def session(self):
        if not self.available():
            raise HTTPException(503, f"{self.label} is not available right now")
        yield _DfSession(self)

    def error(self, error, code):
        return None


class _DfError(Exception):
    def __init__(self, detail, status=400):
        super().__init__(detail)
        self.detail, self.status = detail, status


class _DfSession:
    def __init__(self, engine):
        self.engine = engine
        self.done = {}
        self.entry = "solve"  # set by execute() to the problem's function

    def prefetch(self, datasets, compiled):
        """Run every data set at once; later run() calls read the results."""
        results = self._job(datasets, compiled)
        for tables, found in zip(datasets, results, strict=True):
            self.done[_key(tables)] = found

    def explain(self, tables, compiled):
        """Sail's physical plan for a PySpark answer, its indented lines as plan nodes."""
        if self.engine.name != "pyspark":
            raise HTTPException(400, "A query plan is shown for SQL engines and PySpark")
        found = self._job([tables], compiled, explain=True)[0]
        if "error" in found:
            raise HTTPException(
                400, {"message": found["error"], "line": found.get("line"), "kind": "python"}
            )
        return _sail_nodes(found["plan"])

    def _job(self, datasets, compiled, explain=False):
        from pathlib import Path

        from sqlstepper import python_runner

        inside = python_runner.mode() == "bwrap"
        site = DF_SITE_INSIDE if inside else str(DF_SITE)
        job = {
            "entry": self.entry,
            "engine": self.engine.name,
            "site": site,
            "code": compiled,
            "datasets": datasets,
            "explain": explain,
        }
        limits = python_runner.Limits(
            **DF_LIMITS,
            binds=((str(DF_SITE), DF_SITE_INSIDE),) if inside else (),
            env=(
                ("OPENBLAS_NUM_THREADS", "1"),
                ("OMP_NUM_THREADS", "1"),
                # Sail on one partition: a plan a learner can read, and one core.
                ("SAIL_EXECUTION__DEFAULT_PARALLELISM", "1"),
                # 1 MiB thread stacks keep Sail's threads inside the 2 GiB address space.
                ("SAIL_RUNTIME__STACK_SIZE", "1048576"),
                ("RUST_LOG", "error"),
                # glibc reserves 64 MiB of address space per thread's malloc arena otherwise.
                ("MALLOC_ARENA_MAX", "2"),
                ("TZ", "UTC"),  # no /etc/localtime inside the sandbox
            ),
        )
        harness = (Path(__file__).parent / "df_harness.py").read_text(encoding="utf-8")
        ran = python_runner.run_python(harness, json.dumps(job, default=str), limits=limits)
        if ran.status == "timeout":
            raise HTTPException(408, "The answer exceeded the time limit")
        if ran.status == "memory":
            raise HTTPException(400, "The answer ran out of memory")
        marker = "\x00chalkline-result\x00"
        if marker not in ran.stdout:
            tail = (ran.stderr or ran.stdout).strip().splitlines()[-3:]
            raise HTTPException(
                400,
                {
                    "message": "\n".join(tail)[:600] or "The answer stopped unexpectedly",
                    "line": None,
                    "kind": "python",
                },
            )
        return json.loads(ran.stdout.split(marker, 1)[1])

    def run(self, tables, compiled):
        key = _key(tables)
        if key not in self.done:
            self.prefetch([tables], compiled)
        found = self.done[key]
        if "error" in found:
            raise HTTPException(
                400, {"message": found["error"], "line": found.get("line"), "kind": "python"}
            )
        self.stdout = found.get("stdout", "")
        columns = found["columns"]
        rows, truncated = bounded(columns, found["rows"])
        return columns, rows, truncated


def entry_name(case):
    """The function a dataframe answer defines, named after the problem as LeetCode does:
    "Revenue from paid orders" -> revenue_from_paid_orders."""
    import keyword

    title = (case.get("title") or {}).get("en") or case["id"]
    words = re.findall(r"[a-z0-9]+", title.lower())
    name = ""
    for word in words:
        if len(name) + len(word) + 1 > 40 and name:
            break
        name = f"{name}_{word}" if name else word
    if not name or name[0].isdigit():
        name = f"solve_{name}" if name else "solve"
    return f"{name}_" if keyword.iskeyword(name) else name


def _key(tables):
    return json.dumps(tables, sort_keys=True, default=str)


# --- query plans (2026-12-02): every SQL engine's plan as the same small tree ---------------


def _plan_node(name, detail, estimated=None, actual=None, cost=None, children=()):
    return {
        "name": str(name),
        "detail": [str(item) for item in detail if item not in (None, "", [])][:8],
        "estimated": estimated,
        "actual": actual,
        "cost": cost,
        "children": list(children),
    }


def _short(value, limit=160):
    text = ", ".join(map(str, value)) if isinstance(value, list) else str(value)
    return text if len(text) <= limit else text[: limit - 1] + "…"


PG_DETAIL = (
    ("Relation Name", "Table"),
    ("Alias", "As"),
    ("Join Type", "Join"),
    ("Hash Cond", "Hash on"),
    ("Merge Cond", "Merge on"),
    ("Join Filter", "Join filter"),
    ("Index Name", "Index"),
    ("Index Cond", "Index cond"),
    ("Filter", "Filter"),
    ("Rows Removed by Filter", "Removed by filter"),
    ("Group Key", "Group by"),
    ("Sort Key", "Sort by"),
    ("Strategy", "Strategy"),
    ("Subplan Name", "Subplan"),
    ("CTE Name", "CTE"),
)


def _pg_node(plan):
    detail = [f"{label}: {_short(plan[key])}" for key, label in PG_DETAIL if plan.get(key)]
    return _plan_node(
        plan["Node Type"],
        detail,
        estimated=plan.get("Plan Rows"),
        actual=plan.get("Actual Rows"),
        cost=plan.get("Total Cost"),
        children=[_pg_node(child) for child in plan.get("Plans", ())],
    )


def _sail_nodes(text):
    """Sail's explain() text: `== Physical Plan ==`, then one operator per line, a child two
    spaces deeper than its parent. `Name: detail` becomes a node."""
    roots, stack = [], []
    for line in text.splitlines():
        if not line.strip() or line.lstrip().startswith("=="):
            continue
        depth = (len(line) - len(line.lstrip())) // 2
        name, _, detail = line.strip().partition(": ")
        node = _plan_node(
            name.removesuffix("Exec") or name, [_short(detail, 240)] if detail else []
        )
        while stack and stack[-1][0] >= depth:
            stack.pop()
        (stack[-1][1]["children"] if stack else roots).append(node)
        stack.append((depth, node))
    return roots


def _duck_node(node):
    info = node.get("extra_info") or {}
    estimated = info.get("Estimated Cardinality")
    detail = [
        f"{key}: {_short(value)}".replace("memory.main.", "")
        for key, value in info.items()
        if key != "Estimated Cardinality" and value not in (None, "", [])
    ]
    return _plan_node(
        node.get("name", "?").replace("_", " ").title(),
        detail,
        estimated=int(estimated) if str(estimated or "").isdigit() else None,
        children=[_duck_node(child) for child in node.get("children", ())],
    )


ENGINES = {
    engine.name: engine
    for engine in (
        Postgres(),
        SQLite(),
        DataFrames("pandas", "pandas"),
        DataFrames("pyspark", "PySpark"),
        DuckDB(),
    )
}
SQL_ENGINES = frozenset({"postgres", "sqlite", "duckdb"})
# What the learner chooses from (2026-11-26: SQLite took DuckDB's place in the menu). DuckDB
# still computes the committed catalogue's expected rows and runs the query steps.
OFFERED = ("postgres", "sqlite", "pandas", "pyspark")


def fingerprint(case, catalog_tables):
    """What a problem's expected outputs depend on: its answer, its tables, its hidden data.
    Stored outputs apply only while this is unchanged."""
    import hashlib

    local = case.get("table_data") or {}
    text = json.dumps(
        [
            case.get("solution"),
            reference_engine(case),
            {name: local.get(name) or catalog_tables.get(name) for name in case["tables"]},
            [test["tables"] for test in case.get("hidden_tests") or ()],
        ],
        sort_keys=True,
        default=str,
    )
    return hashlib.sha256(text.encode()).hexdigest()[:24]


def reference_engine(case):
    return case.get("reference_engine") or ("postgres" if case.get("source") else "duckdb")


def reference_outputs(datasets, catalog_tables):
    """Run every reference answer on its own engine over each data set: the expected outputs
    every engine is graded against. [(case, [(name, tables)])] -> ({id: ...}, notes)."""
    found, notes = {}, []
    for case, sets in datasets:
        solution = case.get("solution")
        if not solution:
            continue
        engine = ENGINES[reference_engine(case)]
        tests, sample = [], None
        try:
            compiled = engine.compile(solution, case)
        except HTTPException as error:
            notes.append(f"{case['id']}: reference answer rejected: {error.detail}")
            continue
        with engine.session() as session:
            for name, tables in sets:
                try:
                    columns, rows, truncated = session.run(tables, compiled)
                except (HTTPException, duckdb.Error, psycopg2.Error) as error:
                    detail = getattr(error, "detail", None) or str(error).splitlines()[0]
                    if name == "sample" or case.get("hidden_tests"):
                        notes.append(f"{case['id']} [{name}]: {str(detail)[:160]}")
                    if name == "sample":
                        break
                    continue
                if truncated:
                    continue
                if name == "sample":
                    sample = {"columns": columns, "rows": rows}
                else:
                    tests.append({"name": name, "expected": {"columns": columns, "rows": rows}})
        if sample is None:
            continue
        if not sample["rows"]:
            notes.append(f"{case['id']}: reference answer returns no rows on the sample")
        found[case["id"]] = {
            "fingerprint": fingerprint(case, catalog_tables),
            "engine": engine.name,
            "sample": sample,
            "gradable": bool(sample["rows"]),
            "tests": tests,
        }
    return found, notes
