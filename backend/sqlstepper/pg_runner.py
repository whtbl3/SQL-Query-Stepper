"""PostgreSQL-only read runner; separate from the existing DuckDB visualizer."""

import datetime as dt
import json
import math
import os
import re
import threading
import time
from contextlib import suppress
from decimal import Decimal
from pathlib import Path
from uuid import uuid4

import psycopg2
from psycopg2.extensions import parse_dsn

from sqlstepper.pg_policy import TABLES, QueryRejected, compile_query

ROLE = "chalkline_reader"
ROOT = Path(__file__).resolve().parents[2]
MAX_ROWS = 200
MAX_COLUMNS = 64
MAX_BYTES = 262_144
STATEMENT_MS = 2000
WALL_SECONDS = 3
SLOTS = threading.BoundedSemaphore(4)
# A run waits this long for a free slot (a class pressing Run together) before "busy".
QUEUE_SECONDS = 5


class RunnerError(Exception):
    """`kind` tells the UI whose fault it is: "sql" the learner's query, "unsupported" valid SQL
    this runner does not allow, "system" the parser, the database or the connection."""

    def __init__(self, code, message, status=400, kind=None, hint="", detail=""):
        self.code, self.message, self.status = code, message, status
        self.kind = kind or ("system" if status >= 500 or code == "RUNNER_BUSY" else "sql")
        self.hint, self.detail = hint, detail
        super().__init__(message)

    def payload(self):
        body = {"code": self.code, "message": self.message, "kind": self.kind}
        if self.hint:
            body["hint"] = self.hint
        if self.detail:
            body["detail"] = self.detail
        return body


def explain_pg_error(code, original):
    """A PostgreSQL error in the learner's own SQL, explained in Vietnamese with what to check.
    The original message is kept as `detail` so nothing is hidden."""
    quoted = re.search(r'"([^"]+)"', original)
    name = quoted.group(1) if quoted else ""
    if code == "42703":
        hint = (
            "Check the column's spelling and that it belongs to a table in FROM "
            "(see the exercise's schema)."
        )
        if name.lower() == "price":
            hint = "The price column of products is named unit_price, not price."
        return f"No column “{name}” in the table.", hint
    if code == "42P01":
        return (
            f"No table “{name}”.",
            "Check the table name after FROM; use only the exercise's tables.",
        )
    if code == "42601":
        return (
            "PostgreSQL reports a syntax error.",
            "Check the commas between columns, the order of the keywords (SELECT, FROM, WHERE...) "
            "and that every bracket and quote is closed.",
        )
    if code == "42803":
        return (
            "A column in SELECT is neither in GROUP BY nor in an aggregate.",
            "Every column outside an aggregate (COUNT, SUM...) must be in GROUP BY.",
        )
    if code in {"42883", "42725"}:
        return (
            "The function or operator does not fit the data type.",
            "Check the function name, and that the column's type (number, text, date) "
            "fits the operation.",
        )
    if code in {"42804", "22P02", "22007", "22008"}:
        return (
            "The value and the data type do not match.",
            "Text goes in single quotes 'like this'; numbers need no quotes. "
            "Compare with a value of the column's type.",
        )
    if code == "22012":
        return (
            "Division by zero.",
            "Check the divisor, or use NULLIF(divisor, 0) to avoid dividing by zero.",
        )
    if code == "42702":
        return (
            "The column name is ambiguous.",
            "The column is in more than one table: put the table name first (table.column).",
        )
    return (
        original or "Could not run the PostgreSQL query.",
        "Read the original message below, then check each clause of the query.",
    )


def connection_options():
    dsn = os.environ.get("CHALKLINE_RUNNER_DSN")
    if dsn:
        try:
            config = parse_dsn(dsn)
        except psycopg2.Error:
            raise RunnerError(
                "RUNNER_CONFIG", "The PostgreSQL runner's configuration is not valid.", 503
            ) from None
    else:
        path = ROOT / ".local/sales-orders-postgres/runner.json"
        try:
            config = json.loads(path.read_text())
        except (OSError, ValueError):
            raise RunnerError(
                "RUNNER_UNAVAILABLE", "The PostgreSQL runner is not configured.", 503
            ) from None
    if not isinstance(config, dict) or config.get("user") != ROLE:
        raise RunnerError("RUNNER_CONFIG", "The runner must use its own read-only role.", 503)
    return {
        **config,
        "connect_timeout": 3,
        "application_name": "chalkline_sql_runner",
        "options": "-c default_transaction_read_only=on -c statement_timeout=2000 "
        "-c lock_timeout=250 -c timezone=UTC -c search_path=pg_catalog,sales_orders_v1",
    }


def verify_reader(cursor):
    """Fail closed on elevated/misconfigured credentials, ACL drift or unsafe objects."""
    cursor.execute(
        """SELECT current_user, session_user, r.rolsuper, r.rolcreatedb,
      r.rolcreaterole,r.rolreplication,r.rolbypassrls,r.rolinherit,r.rolconnlimit,
      EXISTS(SELECT FROM pg_auth_members m WHERE m.member=r.oid),
      has_database_privilege(current_database(),'TEMP'),
      EXISTS(SELECT FROM pg_database d WHERE d.datname=current_database() AND d.datdba=r.oid),
      EXISTS(SELECT FROM pg_namespace n WHERE n.nspname NOT LIKE 'pg_%%'
        AND has_schema_privilege(n.oid,'CREATE')),
      EXISTS(SELECT FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace
        WHERE CASE WHEN n.nspname NOT IN ('pg_catalog','information_schema')
          AND n.nspname NOT LIKE 'pg_toast%%' AND c.relkind IN ('r','p','v','m','f')
        THEN has_table_privilege(c.oid,'INSERT,UPDATE,DELETE,TRUNCATE,REFERENCES,TRIGGER') OR
          (has_table_privilege(c.oid,'SELECT') AND (n.nspname<>'sales_orders_v1'
            OR c.relkind<>'r' OR c.relname NOT IN %s)) ELSE false END),
      EXISTS(SELECT FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace
        WHERE CASE WHEN n.nspname NOT LIKE 'pg_%%' AND c.relkind='S'
          THEN has_sequence_privilege(c.oid,'USAGE,UPDATE') ELSE false END),
      EXISTS(SELECT FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace
        WHERE n.nspname='sales_orders_v1')
      FROM pg_roles r WHERE r.rolname=current_user""",
        (tuple(sorted(TABLES)),),
    )
    row = cursor.fetchone()
    if not row or row[0:2] != (ROLE, ROLE) or any(row[2:8]) or not 1 <= row[8] <= 4 or any(row[9:]):
        raise RunnerError(
            "RUNNER_CONFIG", "The PostgreSQL runner's privileges are not limited correctly.", 503
        )
    cursor.execute("SHOW temp_file_limit")
    if cursor.fetchone()[0] not in {"16MB", "16384kB", "8MB", "4MB", "0"}:
        raise RunnerError("RUNNER_CONFIG", "The runner has no limit on temporary files.", 503)
    cursor.execute("SHOW transaction_read_only")
    if cursor.fetchone()[0] != "on":
        raise RunnerError("RUNNER_CONFIG", "The runner requires a read-only transaction.", 503)


def interval_text(value: dt.timedelta) -> str:
    """An interval as PostgreSQL prints it (IntervalStyle postgres): `1 day`, `2 days
    03:00:00`, `00:30:00`, `-1 days -02:00:00`, not Python's `1 day, 0:00:00`."""
    sign = "-" if value < dt.timedelta(0) else ""
    value = abs(value)
    days, seconds, micros = value.days, value.seconds, value.microseconds
    # PostgreSQL says "1 day" but "-1 days".
    parts = [f"{sign}{days} day{'' if days == 1 and not sign else 's'}"] if days else []
    if seconds or micros or not days:
        hours, rest = divmod(seconds, 3600)
        clock = f"{hours:02}:{rest // 60:02}:{rest % 60:02}"
        if micros:
            clock += f".{micros:06}".rstrip("0")
        parts.append(f"{sign}{clock}")
    return " ".join(parts)


def cell(value):
    if value is None or isinstance(value, (str, bool)):
        return value
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, int):
        return value if abs(value) <= 9_007_199_254_740_991 else str(value)
    if isinstance(value, float):
        return value if math.isfinite(value) else str(value)
    if isinstance(value, (dt.date, dt.datetime, dt.time)):
        return value.isoformat()
    if isinstance(value, dt.timedelta):
        return interval_text(value)
    raise RunnerError("UNSUPPORTED_RESULT", "This result type is not supported yet.")


def _cancel(connection):
    # Request cleanup closes its dedicated connection; never shared with another learner.
    with suppress(psycopg2.Error):
        connection.cancel()


def execute_query(sql, allowed_tables, *, max_rows=MAX_ROWS, raw=False):
    """`raw` (grader only) keeps native Python cells and a larger row cap; never exposed to HTTP."""
    start = time.monotonic()
    request_id = uuid4().hex
    try:
        compiled = compile_query(sql, set(allowed_tables))
    except QueryRejected as error:
        raise RunnerError("QUERY_REJECTED", str(error), kind=error.kind, hint=error.hint) from None
    options = connection_options()
    if not SLOTS.acquire(timeout=QUEUE_SECONDS):
        raise RunnerError("RUNNER_BUSY", "The runner is busy. Try again shortly.", 429)
    connection, timer = None, None
    try:
        connection = psycopg2.connect(**options)
        connection.set_session(readonly=True, autocommit=False)
        timer = threading.Timer(WALL_SECONDS, _cancel, (connection,))
        timer.daemon = True
        timer.start()
        with connection.cursor() as control:
            control.execute("SET LOCAL work_mem='4MB'")
            control.execute("SET LOCAL max_parallel_workers_per_gather=0")
            control.execute("SET LOCAL jit=off")
            control.execute("SET LOCAL idle_in_transaction_session_timeout='2s'")
            verify_reader(control)
        with connection.cursor(name="chalkline_result") as cursor:
            cursor.itersize = 1
            cursor.execute(compiled)
            # Named cursor.description is populated after first FETCH, not DECLARE.
            first = cursor.fetchone()
            columns = [column.name for column in cursor.description]
            if len(columns) > MAX_COLUMNS:
                raise RunnerError("RESULT_TOO_WIDE", "The result exceeds 64 columns.")
            rows, truncated = [], False
            size = len(json.dumps(columns, ensure_ascii=False).encode())
            current = first
            while current is not None:
                row = list(current) if raw else [cell(value) for value in current]
                encoded_size = 0 if raw else len(json.dumps(row, ensure_ascii=False).encode())
                if len(rows) == max_rows or size + encoded_size > MAX_BYTES:
                    truncated = True
                    break
                rows.append(row)
                size += encoded_size
                current = cursor.fetchone()
                if time.monotonic() - start > WALL_SECONDS + 3:
                    raise RunnerError("QUERY_TIMEOUT", "The query exceeded the time limit.", 408)
        return {
            "engine": "postgresql",
            "status": "success",
            "columns": columns,
            "rows": rows,
            "truncated": truncated,
            "elapsed_ms": round((time.monotonic() - start) * 1000),
            "request_id": request_id,
        }
    except psycopg2.Error as error:
        code = error.pgcode
        if code == "57014":
            raise RunnerError(
                "QUERY_TIMEOUT",
                "The query exceeded the time limit.",
                408,
                hint=(
                    "Check the WHERE condition and the tables in FROM: the query may be "
                    "returning or reading too many rows."
                ),
            ) from None
        if code in {"53200", "53400", "54000", "54001"}:
            raise RunnerError(
                "RESOURCE_LIMIT",
                "The query exceeded the resource limit.",
                400,
                hint="Add a WHERE condition, or drop the columns and tables you do not need.",
            ) from None
        if code in {"42501", "25006"}:
            raise RunnerError(
                "READ_ONLY", "The query was refused in the read-only environment.", 403
            ) from None
        if not code or code.startswith(("08", "53", "57")):
            raise RunnerError(
                "RUNNER_UNAVAILABLE", "Could not connect to the PostgreSQL runner.", 503
            ) from None
        original = (error.diag.message_primary or "")[:500]
        message, hint = explain_pg_error(code, original)
        raise RunnerError(code, message, hint=hint, detail=original) from None
    finally:
        if timer:
            timer.cancel()
        if connection:
            with suppress(psycopg2.Error):
                connection.rollback()
            connection.close()
        SLOTS.release()
