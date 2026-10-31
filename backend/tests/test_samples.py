"""The sample tables and example queries of the empty page (spec 018) load, and each
example's last step equals DuckDB's own result on the same tables."""

import json
from pathlib import Path

import duckdb
import pytest

from sqlstepper.engine import RID, Engine, ParsedTable
from sqlstepper.markdown import parse_markdown_table
from sqlstepper.steps import build_steps

SAMPLES = json.loads((Path(__file__).parents[2] / "frontend" / "src" / "samples.json").read_text())
EXAMPLES = SAMPLES["examples"]


@pytest.fixture
def shop() -> tuple[Engine, duckdb.DuckDBPyConnection]:
    engine = Engine()
    engine.load_tables(
        [ParsedTable(t["name"], *parse_markdown_table(t["markdown"])) for t in SAMPLES["tables"]]
    )
    # Plain DuckDB with the same tables but no hidden row ids: the source of truth.
    reference = duckdb.connect()
    for t in SAMPLES["tables"]:
        name = t["name"]
        schema = engine.con.execute(f'DESCRIBE "{name}"').fetchall()
        columns = [(col, typ) for col, typ, *_ in schema if col != RID]
        reference.execute(f'CREATE TABLE "{name}" ({", ".join(f"{c} {t}" for c, t in columns)})')
        _, rows = engine.run(f'SELECT * EXCLUDE ({RID}) FROM "{name}"')
        reference.executemany(
            f'INSERT INTO "{name}" VALUES ({", ".join("?" * len(columns))})', rows
        )
    return engine, reference


@pytest.mark.parametrize("example", EXAMPLES, ids=[e["title"] for e in EXAMPLES])
def test_example_matches_duckdb(shop, example):
    engine, reference = shop
    last = build_steps(engine, example["sql"])[-1]
    result = [row for row, st in zip(last.rows, last.row_status, strict=True) if st != "removed"]
    expected = [list(r) for r in reference.execute(example["sql"]).fetchall()]
    # Every example ends with ORDER BY on tie-free keys, so the order is exact.
    assert list(map(repr, result)) == list(map(repr, expected))
    assert result, "an example should return rows"
