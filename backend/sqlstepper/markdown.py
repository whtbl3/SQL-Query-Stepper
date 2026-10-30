"""Parse Markdown tables (`| a | b |` rows) into column names and raw cell values.

A paste may hold several tables, each with a name line above it:

    customers
    | customer_id | name |
    ...
    orders:
    | order_id | customer_id |
"""

import re
from dataclasses import dataclass, field

from sqlstepper.engine import ParsedTable

_SEPARATOR = re.compile(r"^\|?\s*:?-+:?\s*(\|\s*:?-+:?\s*)*\|?$")
_NAME_LINE = re.compile(r"^#*\s*([A-Za-z_][A-Za-z0-9_]*)\s*:?$")

Line = tuple[int, str]  # (1-based line number in the paste, text)


class MarkdownTableError(ValueError):
    pass


@dataclass
class _Block:
    name: str | None
    lines: list[Line] = field(default_factory=list)


def _cells(line: str) -> list[str]:
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|"):
        line = line[:-1]
    return [cell.strip() for cell in line.split("|")]


def _parse_lines(lines: list[Line]) -> tuple[list[str], list[list[str | None]]]:
    if not lines:
        raise MarkdownTableError("The table is empty.")
    header_number, header = lines[0]
    columns = _cells(header)
    if any(not name for name in columns):
        raise MarkdownTableError(f"line {header_number}: every column needs a name.")

    rows: list[list[str | None]] = []
    for number, line in lines[1:]:
        if _SEPARATOR.match(line.strip()):
            continue
        cells = _cells(line)
        if len(cells) != len(columns):
            raise MarkdownTableError(
                f"line {number} has {len(cells)} cells, the header has {len(columns)}."
            )
        rows.append([None if cell == "" or cell.upper() == "NULL" else cell for cell in cells])
    return columns, rows


def parse_markdown_table(text: str) -> tuple[list[str], list[list[str | None]]]:
    """Return (columns, rows) of one table. `NULL` (any case) and empty cells become None."""
    lines = [(n, line) for n, line in enumerate(text.splitlines(), start=1) if line.strip()]
    return _parse_lines(lines)


def _split_blocks(text: str) -> list[_Block]:
    blocks: list[_Block] = []
    current: _Block | None = None
    pending: tuple[int, str] | None = None  # name line waiting for its table
    for number, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if not line:
            current = None
        elif line.startswith("|"):
            if current is None:
                current = _Block(pending[1] if pending else None)
                blocks.append(current)
                pending = None
            current.lines.append((number, line))
        elif match := _NAME_LINE.match(line):
            if pending:
                raise MarkdownTableError(f"line {pending[0]}: name {pending[1]!r} has no table.")
            current = None
            pending = (number, match.group(1))
        else:
            raise MarkdownTableError(
                f"line {number}: expected a table name or a table row starting with '|'."
            )
    if pending:
        raise MarkdownTableError(f"line {pending[0]}: name {pending[1]!r} has no table.")
    return blocks


def parse_markdown_tables(text: str, default_name: str) -> list[ParsedTable]:
    """Parse every table in a paste. One unnamed table takes `default_name`."""
    blocks = _split_blocks(text)
    if not blocks:
        raise MarkdownTableError("No Markdown table found (rows must start with '|').")
    if len(blocks) == 1 and blocks[0].name is None:
        if not default_name.strip():
            raise MarkdownTableError("Give the table a name.")
        blocks[0].name = default_name.strip()
    for block in blocks:
        if block.name is None:
            first_line = block.lines[0][0]
            raise MarkdownTableError(
                f"The table starting on line {first_line} has no name line above it."
            )

    tables: list[ParsedTable] = []
    seen: set[str] = set()
    for block in blocks:
        assert block.name is not None
        if block.name.lower() in seen:
            raise MarkdownTableError(f"Table {block.name!r} appears twice in this paste.")
        seen.add(block.name.lower())
        try:
            columns, rows = _parse_lines(block.lines)
        except MarkdownTableError as e:
            raise MarkdownTableError(f"Table {block.name!r}: {e}") from e
        tables.append(ParsedTable(block.name, columns, rows))
    return tables
