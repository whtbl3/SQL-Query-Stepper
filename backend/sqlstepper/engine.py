"""In-memory DuckDB holding the user's tables. User SQL never gets file or network access."""

import datetime
import re
from dataclasses import dataclass
from typing import Any

import duckdb

from .errors import NotSelect

RID = "__rid"
MAX_ROWS = 1000
_IDENTIFIER = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


class TableError(ValueError):
    pass


@dataclass
class ParsedTable:
    """A table as read from Markdown, CSV or the grid: raw text cells, None for NULL.
    `types` (the grid, spec 033): per column a chosen type, or "auto" to infer it."""

    name: str
    columns: list[str]
    rows: list[list[str | None]]
    types: list[str] | None = None


# A leading zero before another digit makes a code, such as a phone number: text, not a number.
_INTEGER = re.compile(r"^-?(0|[1-9]\d*)$")
_DECIMAL = re.compile(r"^-?((0|[1-9]\d*)(\.\d*)?|\.\d+)([eE][-+]?\d+)?$")
_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
# A date and a time of day ("2026-10-01 08:30:00", "2026-10-01T08:30", seconds and
# fractions optional), maybe with a zone ("Z", "+07:00"); a plain date may be mixed in
# (midnight).
_TIMESTAMP = re.compile(
    r"^\d{4}-\d{2}-\d{2}([ T]\d{2}:\d{2}(:\d{2}(\.\d{1,6})?)?(Z|[+-]\d{2}:?\d{2})?)?$"
)
_BOOLEANS = {"true": True, "false": False}


def _to_date(value: str) -> datetime.date:
    if not _DATE.match(value):
        raise ValueError(value)
    return datetime.date.fromisoformat(value)


def _to_timestamp(value: str) -> datetime.datetime:
    """A TIMESTAMP; a value with a zone is turned into UTC (the column then holds UTC
    times), since a zone-aware column would show in each viewer's own time zone."""
    if not _TIMESTAMP.match(value):
        raise ValueError(value)
    moment = datetime.datetime.fromisoformat(value)
    if moment.tzinfo is not None:
        moment = moment.astimezone(datetime.UTC).replace(tzinfo=None)
    return moment


def _to_boolean(value: str) -> bool:
    return _BOOLEANS[value.lower()]


def _to_integer(value: str) -> int:
    if not _INTEGER.match(value):
        raise ValueError(value)
    return int(value)


def _to_decimal(value: str) -> float:
    if not _DECIMAL.match(value):
        raise ValueError(value)
    return float(value)


# Tried in order; the first type that fits every non-NULL value wins, else VARCHAR.
_TYPES = [
    ("BIGINT", _to_integer),
    ("DOUBLE", _to_decimal),
    ("BOOLEAN", _to_boolean),
    ("DATE", _to_date),
    ("TIMESTAMP", _to_timestamp),
]


# Types a grid column can be given (spec 033): SQL type, converter, what a bad cell is not.
CHOSEN_TYPES: dict[str, tuple[str, Any, str]] = {
    "integer": ("BIGINT", _to_integer, "an integer"),
    "decimal": ("DOUBLE", _to_decimal, "a decimal number"),
    "text": ("VARCHAR", str, "text"),
    "date": ("DATE", _to_date, "a date (YYYY-MM-DD)"),
    "timestamp": ("TIMESTAMP", _to_timestamp, "a timestamp (YYYY-MM-DD HH:MM)"),
    "boolean": ("BOOLEAN", _to_boolean, "true or false"),
}


def _chosen_column(
    values: list[str | None], chosen: str, column: str, errors: list[str]
) -> tuple[str, list[Any]]:
    """Convert a column to the type the user chose; each bad cell adds an error."""
    type_name, convert, word = CHOSEN_TYPES[chosen]
    out: list[Any] = []
    for i, v in enumerate(values):
        if v is None:
            out.append(None)
            continue
        try:
            out.append(convert(v))
        except (ValueError, KeyError):
            errors.append(f"row {i + 1}, column {column}: {v!r} is not {word}")
            out.append(None)
    return type_name, out


def _infer_column(values: list[str | None]) -> tuple[str, list[Any]]:
    """Pick a column type (same rules for Markdown and CSV) and convert its values."""
    if any(v is not None for v in values):
        for type_name, convert in _TYPES:
            try:
                return type_name, [None if v is None else convert(v) for v in values]
            except (ValueError, KeyError):
                continue
    return "VARCHAR", list(values)


def _check_identifier(name: str, what: str) -> None:
    if not _IDENTIFIER.match(name):
        raise TableError(f"Invalid {what} name {name!r}: use letters, digits and _.")
    if name.lower() == RID:
        raise TableError(f"{RID!r} is reserved.")


@dataclass
class LoadResult:
    name: str
    replaced: bool
    row_count: int


@dataclass
class _TypedTable:
    name: str
    column_defs: str
    values: list[list[Any]]


def _prepare(table: ParsedTable) -> _TypedTable:
    """Validate a parsed table and convert its cells; raises TableError naming the table."""
    try:
        _check_identifier(table.name, "table")
        for column in table.columns:
            _check_identifier(column, "column")
    except TableError as e:
        raise TableError(f"Table {table.name!r}: {e}") from e
    if len({c.lower() for c in table.columns}) != len(table.columns):
        raise TableError(f"Table {table.name!r}: column names must be unique.")
    if len(table.rows) > MAX_ROWS:
        raise TableError(
            f"Table {table.name!r} has {len(table.rows):,} rows; the limit is {MAX_ROWS:,}."
        )

    chosen = table.types or ["auto"] * len(table.columns)
    errors: list[str] = []
    typed = [
        _infer_column([row[i] for row in table.rows])
        if chosen[i] in (None, "auto")
        else _chosen_column([row[i] for row in table.rows], chosen[i], column, errors)
        for i, column in enumerate(table.columns)
    ]
    if errors:
        more = f" (and {len(errors) - 5} more)" if len(errors) > 5 else ""
        raise TableError(f"Table {table.name!r}: " + "; ".join(errors[:5]) + more + ".")
    column_defs = ", ".join(
        [f'"{RID}" BIGINT'] + [f'"{c}" {t}' for c, (t, _) in zip(table.columns, typed, strict=True)]
    )
    values = [
        [rid, *(col_values[i] for _, col_values in typed)]
        for i, rid in enumerate(range(1, len(table.rows) + 1))
    ]
    return _TypedTable(table.name, column_defs, values)


class Engine:
    def __init__(self) -> None:
        self.con = duckdb.connect(config={"enable_external_access": False})

    def load_table(self, name: str, columns: list[str], rows: list[list[str | None]]) -> None:
        self.load_tables([ParsedTable(name, columns, rows)])

    def load_tables(self, tables: list[ParsedTable]) -> list[LoadResult]:
        """Create or replace all tables, or none of them if any is invalid."""
        prepared = [_prepare(t) for t in tables]
        existing = {n.lower() for n in self._table_names()}
        self.con.begin()
        try:
            for t in prepared:
                self.con.execute(f'CREATE OR REPLACE TABLE "{t.name}" ({t.column_defs})')
                if t.values:
                    placeholders = ", ".join("?" * len(t.values[0]))
                    self.con.executemany(
                        f'INSERT INTO "{t.name}" VALUES ({placeholders})', t.values
                    )
        except Exception:
            self.con.rollback()
            raise
        self.con.commit()
        return [LoadResult(t.name, t.name.lower() in existing, len(t.values)) for t in prepared]

    def drop_table(self, name: str) -> None:
        matches = [n for n in self._table_names() if n.lower() == name.lower()]
        if not matches:
            raise TableError(f"No table named {name!r}.")
        self.con.execute(f'DROP TABLE "{matches[0]}"')

    def list_tables(self) -> list[dict[str, Any]]:
        tables = []
        for name in self._table_names():
            types = [
                t for c, t, *_ in self.con.execute(f'DESCRIBE "{name}"').fetchall() if c != RID
            ]
            columns, rows = self.run(f'SELECT * FROM "{name}" ORDER BY "{RID}"')
            visible = strip_rid(columns, rows)
            tables.append(
                {
                    "name": name,
                    "columns": visible["columns"],
                    "types": types,
                    "rows": visible["rows"],
                }
            )
        return tables

    def columns_of(self, table: str) -> list[str]:
        """Visible column names of a table; raises duckdb.CatalogException if it is missing."""
        described = self.con.execute(f'DESCRIBE "{table}"').fetchall()
        return [c for c, *_ in described if not is_rid(c)]

    def table_names(self) -> list[str]:
        """Loaded tables; temp tables of CTEs (`__cte_…`) are never listed."""
        return self._table_names()

    def _table_names(self) -> list[str]:
        names = [r[0] for r in self.con.execute("SHOW TABLES").fetchall()]
        return [n for n in names if not n.startswith("__cte_")]

    def validate(self, sql: str) -> None:
        """DuckDB's own verdict on a query as written (spec 047): it must read as exactly one
        SELECT statement and bind on the loaded tables, or DuckDB's error is raised. Called
        only after the SELECT-only check on the parsed tree; this checks DuckDB agrees."""
        statements = self.con.extract_statements(sql)
        if len(statements) != 1 or statements[0].type != duckdb.StatementType.SELECT:
            raise NotSelect("Only SELECT queries can be stepped through.")
        # Bound, not run: errors found only while running (a subquery giving many rows) are
        # left to the steps, which say which row caused them.
        self.con.sql(statements[0].query)

    def run(self, sql: str) -> tuple[list[str], list[tuple[Any, ...]]]:
        result = self.con.execute(sql)
        return [d[0] for d in result.description], result.fetchall()


def is_rid(column: str) -> bool:
    """Hidden row-id columns: `__rid`, or `__rid_<n>` per source in join queries."""
    return column == RID or column.startswith(f"{RID}_")


def is_hidden(column: str) -> bool:
    """Columns we add for our own bookkeeping (row ids, WHERE results); never shown."""
    return is_rid(column) or column.startswith(
        (
            "__where",
            "__part",
            "__members",
            "__in_",
            "__pass_",
            "__val",
            "__frame",
            "__arg",
            "__pk_",
            "__size",
            "__peers",
            "__rank",
            "__src",
        )
    )


def strip_rid(columns: list[str], rows: list[tuple[Any, ...]]) -> dict[str, Any]:
    """Drop hidden columns (row ids, WHERE results) before showing a table to the user."""
    keep = [i for i, c in enumerate(columns) if not is_hidden(c)]
    return {
        "columns": [columns[i] for i in keep],
        "rows": [[row[i] for i in keep] for row in rows],
    }


def row_ids(columns: list[str], rows: list[tuple[Any, ...]]) -> list[list[int | None]]:
    """Per row, the hidden row ids in column order (one per source table)."""
    rid_at = [i for i, c in enumerate(columns) if is_rid(c)]
    return [[row[i] for i in rid_at] for row in rows]
