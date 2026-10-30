"""In-memory DuckDB holding the user's tables. User SQL never gets file or network access."""

import re
from typing import Any

import duckdb

RID = "__rid"
_IDENTIFIER = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


class TableError(ValueError):
    pass


def _parse_number(value: str) -> int | float | None:
    try:
        return int(value)
    except ValueError:
        pass
    try:
        return float(value)
    except ValueError:
        return None


def _infer_column(values: list[str | None]) -> tuple[str, list[Any]]:
    """Pick BIGINT, DOUBLE or VARCHAR for a column and convert its values."""
    present = [v for v in values if v is not None]
    numbers = [_parse_number(v) for v in present]
    if present and all(isinstance(n, int) for n in numbers):
        return "BIGINT", [None if v is None else int(v) for v in values]
    if present and all(n is not None for n in numbers):
        return "DOUBLE", [None if v is None else float(v) for v in values]
    return "VARCHAR", list(values)


def _check_identifier(name: str, what: str) -> None:
    if not _IDENTIFIER.match(name):
        raise TableError(f"Invalid {what} name {name!r}: use letters, digits and _.")
    if name.lower() == RID:
        raise TableError(f"{RID!r} is reserved.")


class Engine:
    def __init__(self) -> None:
        self.con = duckdb.connect(config={"enable_external_access": False})

    def load_table(self, name: str, columns: list[str], rows: list[list[str | None]]) -> None:
        _check_identifier(name, "table")
        for column in columns:
            _check_identifier(column, "column")
        if len({c.lower() for c in columns}) != len(columns):
            raise TableError("Column names must be unique.")

        typed = [_infer_column([row[i] for row in rows]) for i in range(len(columns))]
        column_defs = ", ".join(
            [f'"{RID}" BIGINT'] + [f'"{c}" {t}' for c, (t, _) in zip(columns, typed, strict=True)]
        )
        values = [
            [rid, *(col_values[i] for _, col_values in typed)]
            for i, rid in enumerate(range(1, len(rows) + 1))
        ]
        self.con.execute(f'CREATE OR REPLACE TABLE "{name}" ({column_defs})')
        if values:
            placeholders = ", ".join("?" * (len(columns) + 1))
            self.con.executemany(f'INSERT INTO "{name}" VALUES ({placeholders})', values)

    def list_tables(self) -> list[dict[str, Any]]:
        names = [r[0] for r in self.con.execute("SHOW TABLES").fetchall()]
        tables = []
        for name in names:
            columns, rows = self.run(f'SELECT * FROM "{name}" ORDER BY "{RID}"')
            tables.append({"name": name, **strip_rid(columns, rows)})
        return tables

    def run(self, sql: str) -> tuple[list[str], list[tuple[Any, ...]]]:
        result = self.con.execute(sql)
        return [d[0] for d in result.description], result.fetchall()


def strip_rid(columns: list[str], rows: list[tuple[Any, ...]]) -> dict[str, Any]:
    """Drop hidden row-id columns before showing a table to the user."""
    keep = [i for i, c in enumerate(columns) if c != RID]
    return {
        "columns": [columns[i] for i in keep],
        "rows": [[row[i] for i in keep] for row in rows],
    }
