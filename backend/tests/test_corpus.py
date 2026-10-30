"""Correctness: the last step of every corpus query equals DuckDB's own result."""

from collections import Counter
from pathlib import Path

import pytest

from sqlstepper.steps import build_steps

CORPUS = sorted((Path(__file__).parent / "corpus").glob("*.sql"))


@pytest.mark.parametrize("path", CORPUS, ids=[p.stem for p in CORPUS])
def test_last_step_matches_duckdb(path, engine, reference):
    sql = path.read_text()
    expected = reference.execute(sql)
    expected_columns = [d[0] for d in expected.description]
    expected_rows = [list(row) for row in expected.fetchall()]

    last = build_steps(engine, sql)[-1]

    assert last.columns == expected_columns
    assert Counter(map(repr, last.rows)) == Counter(map(repr, expected_rows))
