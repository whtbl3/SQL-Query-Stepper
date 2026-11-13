"""The course's PostgreSQL dataset, copied once into its own DuckDB engine so the Stepper can
show an exercise's query step by step on the very rows it is graded on. The copy is read
from the seeded database (never from the learner's SQL), table by table, from the dataset's
published metadata."""

import datetime as dt
import json
import threading
from decimal import Decimal
from typing import Any

import psycopg2
from psycopg2 import sql as pgsql

from sqlstepper.content_system import ROOT
from sqlstepper.engine import Engine, ParsedTable
from sqlstepper.pg_runner import RunnerError, connection_options

DATASETS = ROOT / "content" / "datasets.json"

_engines: dict[str, Engine] = {}
_lock = threading.Lock()


def _kind(pg_type: str) -> str:
    """The grid type (engine.CHOSEN_TYPES) for a PostgreSQL column type."""
    name = pg_type.lower()
    if name.startswith(("int", "bigint", "smallint", "serial", "bigserial")):
        return "integer"
    if name.startswith(("numeric", "decimal", "real", "double", "float")):
        return "decimal"
    if name.startswith("bool"):
        return "boolean"
    if name.startswith("timestamp"):
        return "timestamp"
    if name == "date":
        return "date"
    return "text"


def _text(value: Any) -> str | None:
    if value is None:
        return None
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, dt.datetime):
        if value.tzinfo is not None:
            value = value.astimezone(dt.UTC).replace(tzinfo=None)
        return value.strftime("%Y-%m-%d %H:%M:%S")
    if isinstance(value, dt.date):
        return value.isoformat()
    if isinstance(value, Decimal):
        return format(value, "f")
    return str(value)


def _read(dataset_id: str) -> list[ParsedTable]:
    metadata = json.loads(DATASETS.read_text(encoding="utf-8")).get(dataset_id)
    if metadata is None:
        raise RunnerError("DATASET_NOT_FOUND", "Dataset not found.", 404)
    tables = []
    connection = psycopg2.connect(**connection_options())
    try:
        connection.set_session(readonly=True)
        with connection.cursor() as cursor:
            for table in metadata["tables"]:
                columns = [c["name"] for c in table["columns"]]
                cursor.execute(
                    pgsql.SQL("SELECT {} FROM {}").format(
                        pgsql.SQL(", ").join(pgsql.Identifier(c) for c in columns),
                        pgsql.Identifier(table["name"]),
                    )
                )
                rows = [[_text(v) for v in row] for row in cursor.fetchall()]
                types = [_kind(c["type"]) for c in table["columns"]]
                tables.append(ParsedTable(table["name"], columns, rows, types))
    finally:
        connection.close()
    return tables


def dataset_engine(dataset_id: str) -> Engine:
    """A DuckDB engine holding the dataset's tables, built on first use and then kept."""
    with _lock:
        found = _engines.get(dataset_id)
        if found is None:
            try:
                tables = _read(dataset_id)
            except psycopg2.Error as error:
                raise RunnerError(
                    "RUNNER_UNAVAILABLE", "Could not read the PostgreSQL dataset.", 503
                ) from error
            found = Engine()
            found.load_tables(tables)
            _engines[dataset_id] = found
        return found
