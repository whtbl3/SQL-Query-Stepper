"""The course's own data (spec 047): an authoring tool, not part of the server.

The author keeps the course's tables in `docs/lessons/du-lieu/seed.sql` (CREATE, INSERT and
UPDATE statements). This runs that trusted file once in a fresh DuckDB, offline, and writes
`frontend/src/learn/course-data.json` in the shape `/api/tables/grid` loads, the types as the
seed declares them. Learners' SQL never comes here.

    uv run python -m sqlstepper.course_data          # write the JSON (make course-data)
"""

import json
import re
import sys
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[2]
SEED = ROOT / "docs" / "lessons" / "du-lieu" / "seed.sql"
OUT = ROOT / "frontend" / "src" / "learn" / "course-data.json"

# DuckDB's type of a seed column, as a grid column's chosen type.
_TYPES = {"INTEGER": "integer", "BIGINT": "integer", "VARCHAR": "text", "DATE": "date"}


def descriptions(seed: str) -> dict[str, dict[str, str]]:
    """Each column's description, as the seed writes it after "--" on the column's line in
    its CREATE TABLE (spec 048): table -> column -> description."""
    out: dict[str, dict[str, str]] = {}
    for table, body in re.findall(r"(?is)CREATE TABLE\s+(\w+)\s*\((.*?)\n\);", seed):
        for line in body.splitlines():
            found = re.match(r"^\s+(\w+)\s+[A-Z]+\b.*?--\s*(.+?)\s*$", line)
            if found and found.group(1).upper() not in ("PRIMARY", "FOREIGN"):
                out.setdefault(table, {})[found.group(1)] = found.group(2)
    return out


def _cell(value) -> str | None:
    return None if value is None else str(value)


def build(seed: str) -> dict:
    """The seed's tables, in the order it creates them, each with its typed columns and rows
    in primary-key order (the first column)."""
    con = duckdb.connect(":memory:")
    con.execute(seed)
    names = [
        row[0]
        for row in con.execute(
            "SELECT table_name FROM duckdb_tables() ORDER BY table_oid"
        ).fetchall()
    ]
    said = descriptions(seed)
    tables = []
    for name in names:
        described = con.execute(f'DESCRIBE "{name}"').fetchall()
        columns = []
        for column, kind, *_ in described:
            if kind not in _TYPES:
                raise ValueError(f"{name}.{column}: type {kind} has no grid type")
            entry = {"name": column, "type": _TYPES[kind]}
            if said.get(name, {}).get(column):
                entry["description"] = said[name][column]
            columns.append(entry)
        rows = con.execute(f'SELECT * FROM "{name}" ORDER BY 1').fetchall()
        tables.append(
            {"name": name, "columns": columns, "rows": [[_cell(v) for v in r] for r in rows]}
        )
    con.close()
    return {"tables": tables}


def main() -> None:
    data = build(SEED.read_text())
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n")
    sizes = ", ".join(f"{t['name']} {len(t['rows'])}" for t in data["tables"])
    print(f"{OUT.relative_to(ROOT)}: {sizes}")


if __name__ == "__main__":
    main()
    sys.exit(0)
