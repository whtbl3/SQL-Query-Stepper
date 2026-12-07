"""PostgreSQL for the interview problems (2026-11-26): every data set in its own schema.

The interview problems run on any engine the learner picks; this is the PostgreSQL one.
Each data set of a problem (its sample tables, then its hidden tests or generated variants)
is loaded once into a schema named after a hash of its contents, in a database of its own,
`chalkline_interviews`. Learners' queries run as `chalkline_iv_reader`: read-only, SELECT on
those schemas only, no TEMP or CREATE, a two-second statement limit. Loading needs an
administrator and is never done on a request:

    datasets/sales_orders_v1/manage.sh interviews-init

which also runs every reference answer and stores the expected outputs, so a problem is
graded against the same rows whatever engine the learner chose.
"""

import hashlib
import json
import os
import secrets
import sys
import threading
import time
from pathlib import Path

import psycopg2
from psycopg2 import sql

ROOT = Path(__file__).resolve().parents[2]
STATE = ROOT / ".local/interview-pg"
CONFIG = STATE / "runner.json"
PASSFILE = STATE / "reader.pgpass"
EXPECTED = STATE / "expected.json"
DATABASE = "chalkline_interviews"
ROLE = "chalkline_iv_reader"
ROLE_COMMENT = "Chalkline interview read-only runner v1"
PREFIX = "iv_"
# Part of every schema's hash: raise it when the way tables are loaded changes.
LAYOUT = 2
STATEMENT_MS = 2000
TYPES = {
    "BIGINT": "bigint",
    "INTEGER": "integer",
    "INT": "integer",
    "SMALLINT": "integer",
    # Money and measures: NUMERIC, as the sources' DECIMAL columns, so ROUND(x, 2) works.
    "DOUBLE": "numeric",
    "DECIMAL": "numeric",
    "NUMERIC": "numeric",
    "FLOAT": "numeric",
    "REAL": "numeric",
    "VARCHAR": "text",
    "TEXT": "text",
    "DATE": "date",
    "TIMESTAMP": "timestamp",
    "BOOLEAN": "boolean",
    "TIME": "time",
    "INTERVAL": "interval",
}


class Unavailable(Exception):
    """The PostgreSQL engine is not set up on this machine (no interviews-init yet)."""


def schema_of(tables):
    """The schema that holds these tables: a hash of their names, columns and rows."""
    contents = {name: [table["columns"], table["rows"]] for name, table in sorted(tables.items())}
    text = json.dumps(
        [LAYOUT, contents],
        sort_keys=True,
        default=str,
    )
    return PREFIX + hashlib.sha256(text.encode()).hexdigest()[:20]


def pg_type(kind):
    return TYPES.get(kind.upper().split("(")[0].strip(), "text")


# --- learner runs ---------------------------------------------------------------------------

_config_lock = threading.Lock()
_config: dict | None = None


def options():
    global _config
    with _config_lock:
        if _config is None:
            try:
                found = json.loads(CONFIG.read_text())
            except (OSError, ValueError):
                raise Unavailable("PostgreSQL is not set up for the interview problems") from None
            if not isinstance(found, dict) or found.get("user") != ROLE:
                raise Unavailable("The interview runner must use its own read-only role")
            _config = found
    return {
        **_config,
        "connect_timeout": 3,
        "application_name": "chalkline_interviews",
        "options": f"-c default_transaction_read_only=on -c statement_timeout={STATEMENT_MS} "
        "-c lock_timeout=250 -c timezone=UTC -c search_path=pg_catalog",
    }


def connect():
    try:
        connection = psycopg2.connect(**options())
    except psycopg2.OperationalError as error:
        raise Unavailable("Could not reach the interview PostgreSQL server") from error
    connection.set_session(readonly=True, autocommit=False)
    return connection


def run(connection, schema, query, limit):
    """Run one query on one data set's schema; (columns, up to `limit` raw rows). Rolled back."""
    try:
        with connection.cursor() as cursor:
            # Only the data set's schema is visible by name; pg_catalog comes first so a
            # table cannot shadow a built-in function or type.
            cursor.execute(
                sql.SQL("SET LOCAL search_path = pg_catalog, {}").format(sql.Identifier(schema))
            )
            cursor.execute(query)
            if cursor.description is None:
                return [], []
            return [item.name for item in cursor.description], cursor.fetchmany(limit)
    finally:
        connection.rollback()


# --- provisioning (administrator only) -----------------------------------------------------


def _datasets(pending=None):
    """Every problem's data sets: [(case, name, tables)], the sample first."""
    from sqlstepper import interview_api

    found = []
    data = interview_api.catalog()
    for case in [*data["cases"], *([pending] if pending else [])]:
        # A problem without sample tables cannot run anywhere; one marked not runnable only
        # because DuckDB could not run its answer (sql-practice) is tried here.
        local = case.get("table_data") or {}
        if not case["tables"] or any(
            name not in local and name not in data["tables"] for name in case["tables"]
        ):
            continue
        sample = interview_api.sample_tables(case)
        sets = [("sample", sample)]
        if case.get("hidden_tests"):
            sets += [(test["name"], test["tables"]) for test in case["hidden_tests"]]
        else:
            sets += interview_api.variant_tables(sample)
        found.append((case, sets))
    return found


INT4 = range(-(2**31), 2**31)


def column_types(table):
    """PostgreSQL types of a table's columns. A BIGINT column whose values all fit INTEGER
    is INTEGER, as in the sources: make_date(integer, integer, integer) takes no bigint."""
    found = []
    for index, (_column, kind) in enumerate(table["columns"]):
        chosen = pg_type(kind)
        if chosen == "bigint" and all(
            row[index] is None or (isinstance(row[index], int) and row[index] in INT4)
            for row in table["rows"]
        ):
            chosen = "integer"
        found.append(chosen)
    return found


def run_draft(connection, tables, query, limit):
    """Expose unprovisioned draft rows to a checked SELECT on the read-only connection."""
    definitions = []
    for name, table in tables.items():
        names = sql.SQL(", ").join(sql.Identifier(column) for column, _ in table["columns"])
        types = [sql.SQL(kind) for kind in column_types(table)]
        cast = sql.SQL("{}::{}")
        rows = table["rows"]
        if rows:
            values = sql.SQL(", ").join(
                sql.SQL("({})").format(
                    sql.SQL(", ").join(
                        cast.format(sql.Literal(value), kind)
                        for kind, value in zip(types, row, strict=True)
                    )
                )
                for row in rows
            )
            body = sql.SQL("VALUES {}").format(values)
        else:
            body = sql.SQL("SELECT {} WHERE FALSE").format(
                sql.SQL(", ").join(cast.format(sql.SQL("NULL"), kind) for kind in types)
            )
        definitions.append(sql.SQL("{} ({}) AS ({})").format(sql.Identifier(name), names, body))
    statement = sql.SQL("WITH {} SELECT * FROM ({}) AS _draft_answer").format(
        sql.SQL(", ").join(definitions), sql.SQL(query)
    )
    return run(connection, "pg_catalog", statement, limit)


def _load_schema(cursor, schema, tables):
    cursor.execute(sql.SQL("CREATE SCHEMA {}").format(sql.Identifier(schema)))
    for name, table in tables.items():
        cursor.execute(
            sql.SQL("CREATE TABLE {}.{} ({})").format(
                sql.Identifier(schema),
                sql.Identifier(name),
                sql.SQL(", ").join(
                    sql.SQL("{} {}").format(sql.Identifier(column), sql.SQL(kind))
                    for (column, _), kind in zip(table["columns"], column_types(table), strict=True)
                ),
            )
        )
        if table["rows"]:
            cursor.executemany(
                sql.SQL("INSERT INTO {}.{} VALUES ({})").format(
                    sql.Identifier(schema),
                    sql.Identifier(name),
                    sql.SQL(", ").join(sql.Placeholder() * len(table["columns"])),
                ),
                table["rows"],
            )
    cursor.execute(
        sql.SQL("GRANT USAGE ON SCHEMA {} TO {}").format(
            sql.Identifier(schema), sql.Identifier(ROLE)
        )
    )
    cursor.execute(
        sql.SQL("GRANT SELECT ON ALL TABLES IN SCHEMA {} TO {}").format(
            sql.Identifier(schema), sql.Identifier(ROLE)
        )
    )


def _ensure_database(admin_options):
    admin = psycopg2.connect(**admin_options, dbname="postgres", connect_timeout=3)
    admin.autocommit = True
    try:
        with admin.cursor() as cursor:
            cursor.execute("SELECT rolsuper FROM pg_roles WHERE rolname = current_user")
            if cursor.fetchone() != (True,):
                raise RuntimeError("interviews-init needs an administrator connection")
            cursor.execute("SELECT 1 FROM pg_database WHERE datname = %s", (DATABASE,))
            if cursor.fetchone() is None:
                cursor.execute(
                    sql.SQL("CREATE DATABASE {} ENCODING 'UTF8'").format(sql.Identifier(DATABASE))
                )
            cursor.execute("SELECT oid FROM pg_roles WHERE rolname = %s", (ROLE,))
            row = cursor.fetchone()
            if row is None:
                cursor.execute(
                    sql.SQL(
                        "CREATE ROLE {} LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT "
                        "NOREPLICATION NOBYPASSRLS CONNECTION LIMIT 8"
                    ).format(sql.Identifier(ROLE))
                )
                cursor.execute(
                    sql.SQL("COMMENT ON ROLE {} IS {}").format(
                        sql.Identifier(ROLE), sql.Literal(ROLE_COMMENT)
                    )
                )
            else:
                cursor.execute("SELECT shobj_description(%s, 'pg_authid')", (row[0],))
                if cursor.fetchone() != (ROLE_COMMENT,):
                    raise RuntimeError(f"Refusing to adopt an unrecognized {ROLE} role")
            for setting, value in (
                ("default_transaction_read_only", "on"),
                ("statement_timeout", f"{STATEMENT_MS}ms"),
                ("lock_timeout", "250ms"),
                ("idle_in_transaction_session_timeout", "5s"),
                ("work_mem", "4MB"),
                ("temp_file_limit", "16MB"),
                ("max_parallel_workers_per_gather", "0"),
                ("jit", "off"),
                ("timezone", "UTC"),
                ("search_path", "pg_catalog"),
            ):
                cursor.execute(
                    sql.SQL("ALTER ROLE {} SET {} = {}").format(
                        sql.Identifier(ROLE), sql.Identifier(setting), sql.Literal(value)
                    )
                )
            # The sales-orders database stays out of reach of this role.
            cursor.execute(
                "SELECT datname FROM pg_database WHERE NOT datistemplate AND datname <> %s",
                (DATABASE,),
            )
            for (name,) in cursor.fetchall():
                cursor.execute(
                    sql.SQL("REVOKE CONNECT ON DATABASE {} FROM {}").format(
                        sql.Identifier(name), sql.Identifier(ROLE)
                    )
                )
    finally:
        admin.close()


def _password(cursor):
    if PASSFILE.exists():
        password = PASSFILE.read_text().strip().rsplit(":", 1)[1]
    else:
        password = secrets.token_urlsafe(32)
    cursor.execute("SET password_encryption = 'scram-sha-256'")
    cursor.execute(
        sql.SQL("ALTER ROLE {} PASSWORD {}").format(sql.Identifier(ROLE), sql.Literal(password))
    )
    return password


def _hba(cursor):
    """A managed cluster (manage.sh) gets the SCRAM rule for this role; an external server's
    pg_hba.conf is the administrator's business."""
    cursor.execute("SELECT current_setting('hba_file')")
    hba = Path(cursor.fetchone()[0]).resolve()
    managed = (ROOT / ".local/sales-orders-postgres/data/pg_hba.conf").resolve()
    if hba != managed:
        return
    rule = f"local {DATABASE} {ROLE} scram-sha-256"
    lines = [line for line in hba.read_text().splitlines() if line.strip() != rule]
    hba.write_text(rule + "\n" + "\n".join(lines) + "\n")
    cursor.execute("SELECT pg_reload_conf()")


def _write_private(path, text):
    temporary = path.with_suffix(path.suffix + ".tmp")
    fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as file:
        file.write(text)
    temporary.replace(path)


def setup():
    """Create or refresh the database, the reader, every data set's schema and the expected
    outputs. Idempotent: unchanged data sets keep their schema; stale ones are dropped."""
    from sqlstepper import interview_engines

    STATE.mkdir(parents=True, exist_ok=True, mode=0o700)
    base = {}  # libpq reads the administrator's PGHOST, PGPORT and PGUSER (manage.sh)
    _ensure_database(base)
    admin = psycopg2.connect(**base, dbname=DATABASE, connect_timeout=3)
    admin.autocommit = True
    pending_path = os.environ.get("CHALKLINE_PENDING_INTERVIEW")
    pending = json.loads(Path(pending_path).read_text()) if pending_path else None
    datasets = _datasets(pending) if pending else _datasets()
    try:
        with admin.cursor() as cursor:
            cursor.execute(
                sql.SQL("REVOKE ALL ON DATABASE {} FROM PUBLIC").format(sql.Identifier(DATABASE))
            )
            cursor.execute(
                sql.SQL("GRANT CONNECT ON DATABASE {} TO {}").format(
                    sql.Identifier(DATABASE), sql.Identifier(ROLE)
                )
            )
            cursor.execute("REVOKE ALL ON SCHEMA public FROM PUBLIC")
            cursor.execute(
                "SELECT nspname FROM pg_namespace WHERE nspname LIKE %s", (PREFIX + "%",)
            )
            existing = {name for (name,) in cursor.fetchall()}
            wanted = {}
            for _case, sets in datasets:
                for _name, tables in sets:
                    wanted.setdefault(schema_of(tables), tables)
            for schema in sorted(set(wanted) - existing):
                cursor.execute("BEGIN")
                _load_schema(cursor, schema, wanted[schema])
                cursor.execute("COMMIT")
            for schema in sorted(existing - set(wanted)):
                cursor.execute(sql.SQL("DROP SCHEMA {} CASCADE").format(sql.Identifier(schema)))
            password = _password(cursor)
            _hba(cursor)
            host, port = admin.info.host, admin.info.port
    finally:
        admin.close()

    def escape(value):
        return str(value).replace("\\", "\\\\").replace(":", "\\:")

    _write_private(PASSFILE, ":".join(map(escape, [host, port, DATABASE, ROLE, password])) + "\n")
    config = {
        "host": host,
        "port": str(port),
        "dbname": DATABASE,
        "user": ROLE,
        "passfile": str(PASSFILE),
    }
    for attempt in range(20):
        try:
            psycopg2.connect(**config, connect_timeout=3).close()
            break
        except psycopg2.OperationalError:
            if attempt == 19:
                raise
            time.sleep(0.05)  # pg_reload_conf signals the server asynchronously
    _write_private(CONFIG, json.dumps(config))
    global _config
    _config = None
    from sqlstepper import interview_api

    catalog_tables = interview_api.catalog()["tables"]
    expected, notes = interview_engines.reference_outputs(datasets, catalog_tables)
    _write_private(EXPECTED, json.dumps({"schema_version": 1, "cases": expected}) + "\n")
    print(f"Interview PostgreSQL ready: {len(wanted)} data sets, {len(expected)} problems")
    for line in notes:
        print("  " + line)


if __name__ == "__main__":
    try:
        setup()
    except (psycopg2.Error, OSError, RuntimeError) as error:
        print(f"interviews-init failed: {str(error).splitlines()[0][:300]}", file=sys.stderr)
        raise SystemExit(1) from None
