"""Parse a Markdown table (`| a | b |` rows) into column names and raw cell values."""

import re

_SEPARATOR = re.compile(r"^\|?\s*:?-+:?\s*(\|\s*:?-+:?\s*)*\|?$")


class MarkdownTableError(ValueError):
    pass


def _cells(line: str) -> list[str]:
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|"):
        line = line[:-1]
    return [cell.strip() for cell in line.split("|")]


def parse_markdown_table(text: str) -> tuple[list[str], list[list[str | None]]]:
    """Return (columns, rows). `NULL` (any case) and empty cells become None."""
    lines = [line for line in text.strip().splitlines() if line.strip()]
    if not lines:
        raise MarkdownTableError("The table is empty.")
    columns = _cells(lines[0])
    if any(not name for name in columns):
        raise MarkdownTableError("Every column in the header row needs a name.")

    rows: list[list[str | None]] = []
    for number, line in enumerate(lines[1:], start=2):
        if _SEPARATOR.match(line.strip()):
            continue
        cells = _cells(line)
        if len(cells) != len(columns):
            raise MarkdownTableError(
                f"Line {number} has {len(cells)} cells, the header has {len(columns)}."
            )
        rows.append([None if cell == "" or cell.upper() == "NULL" else cell for cell in cells])
    return columns, rows
