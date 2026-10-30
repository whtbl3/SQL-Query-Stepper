"""Parse CSV text with a header row into raw cell values.

Python's csv module is used instead of DuckDB's reader so that types come from the same
rules as Markdown (engine._infer_column), and because user DuckDB has no file access.
"""

import csv
import io

from sqlstepper.engine import ParsedTable


class CsvError(ValueError):
    pass


def parse_csv(text: str, name: str) -> ParsedTable:
    """`NULL` (any case) and empty cells become None; blank lines are skipped."""
    reader = csv.reader(io.StringIO(text.removeprefix("﻿")), skipinitialspace=True)
    columns: list[str] | None = None
    rows: list[list[str | None]] = []
    try:
        for record in reader:
            if not record or all(not cell.strip() for cell in record):
                continue
            cells = [cell.strip() for cell in record]
            if columns is None:
                if any(not c for c in cells):
                    raise CsvError(
                        f"Table {name!r}: line {reader.line_num}: every column needs a name."
                    )
                columns = cells
                continue
            if len(cells) != len(columns):
                raise CsvError(
                    f"Table {name!r}: line {reader.line_num} has {len(cells)} cells, "
                    f"the header has {len(columns)}."
                )
            rows.append([None if c == "" or c.upper() == "NULL" else c for c in cells])
    except csv.Error as e:
        raise CsvError(f"Table {name!r}: line {reader.line_num}: {e}") from e
    if columns is None:
        raise CsvError(f"Table {name!r}: the file is empty.")
    return ParsedTable(name, columns, rows)
