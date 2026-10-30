"""Correctness: the last step of every corpus query equals DuckDB's own result."""

from collections import Counter
from pathlib import Path

import pytest
import sqlglot

from sqlstepper.steps import build_steps

CORPUS = sorted((Path(__file__).parent / "corpus").glob("*.sql"))


@pytest.mark.parametrize("path", CORPUS, ids=[p.stem for p in CORPUS])
def test_last_step_matches_duckdb(path, engine, reference):
    sql = path.read_text()
    expected = reference.execute(sql)
    expected_columns = [d[0] for d in expected.description]
    expected_rows = [list(row) for row in expected.fetchall()]

    last = build_steps(engine, sql)[-1]
    # The last step may list rows it removed (DISTINCT, LIMIT); the result is the rest.
    result = [row for row, st in zip(last.rows, last.row_status, strict=True) if st != "removed"]

    assert last.columns == expected_columns
    # Only a top-level ORDER BY fixes the order (not one inside OVER (...)).
    if sqlglot.parse_one(sql, read="duckdb").args.get("order"):
        # Corpus queries with ORDER BY sort on tie-free keys, so the order is exact.
        assert list(map(repr, result)) == list(map(repr, expected_rows))
    else:
        assert Counter(map(repr, result)) == Counter(map(repr, expected_rows))
