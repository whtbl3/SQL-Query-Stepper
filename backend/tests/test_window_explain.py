"""Why each window value is what it is (spec 007). Rows: a → ids 4,1,2,3; b → ids 5,6."""

import pytest

from sqlstepper.engine import Engine
from sqlstepper.markdown import parse_markdown_tables
from sqlstepper.steps import build_steps

from .test_window_steps import S


@pytest.fixture
def engine_s() -> Engine:
    engine = Engine()
    engine.load_tables(parse_markdown_tables(S, ""))
    return engine


def step_of(engine, sql):
    return next(s for s in build_steps(engine, sql) if s.kind == "window")


def test_aggregate_over_the_frame(engine_s):
    step = step_of(engine_s, "SELECT id, SUM(x) OVER (PARTITION BY g ORDER BY x) FROM s")
    assert step.reasons[2] == "SUM(x) = 5 + 10 + 20 + 20 = 55"
    assert step.reasons[5] == "SUM(x) = 7: the only value (1 NULL skipped)"


def test_default_frame_text_and_tie_note(engine_s):
    step = step_of(engine_s, "SELECT id, SUM(x) OVER (PARTITION BY g ORDER BY x) FROM s")
    assert step.detail["frame_text"] == (
        "from the start of the partition to this row, plus the rows tied with it "
        "(the default RANGE frame)"
    )
    assert any("tied" in n and "same value" in n for n in step.detail["notes"])


def test_whole_partition_and_explicit_frames(engine_s):
    step = step_of(engine_s, "SELECT id, SUM(x) OVER (PARTITION BY g) FROM s")
    assert step.detail["frame_text"] == "the whole partition"
    assert step.detail["notes"] == []
    step = step_of(
        engine_s,
        "SELECT id, AVG(x) OVER (ORDER BY id ROWS BETWEEN 1 PRECEDING AND 1 FOLLOWING) FROM s",
    )
    assert step.detail["frame_text"] == "ROWS from 1 row before to 1 row after this row"


def test_ranking_functions(engine_s):
    w = "OVER (PARTITION BY g ORDER BY x)"
    step = step_of(engine_s, f"SELECT id, ROW_NUMBER() {w} FROM s")
    assert step.reasons[3] == "row 4 of 4 in its partition"
    assert step.detail["frame_text"] == "frames do not apply to ROW_NUMBER"
    step = step_of(engine_s, f"SELECT id, RANK() {w} FROM s")
    assert step.reasons[3] == "RANK 3: 2 rows come before; tied rows share a rank"
    step = step_of(engine_s, f"SELECT id, DENSE_RANK() {w} FROM s")
    assert step.reasons[3] == "DENSE_RANK 3: 2 distinct values come before"


def test_lag_and_lead(engine_s):
    step = step_of(engine_s, "SELECT id, LAG(x) OVER (PARTITION BY g ORDER BY id) FROM s")
    # Partition a by id: 1, 2, 3, 4.
    assert step.reasons[0] == "no row 1 before in this partition → NULL"
    assert step.reasons[1] == "value of row #1 (1 row before)"
    step = step_of(engine_s, "SELECT id, LEAD(x, 2, 0) OVER (PARTITION BY g ORDER BY id) FROM s")
    assert step.reasons[0] == "value of row #3 (2 rows after)"
    assert step.reasons[3] == "no row 2 after in this partition → default 0"


def test_last_value_trap(engine_s):
    step = step_of(engine_s, "SELECT id, LAST_VALUE(x) OVER (PARTITION BY g ORDER BY x) FROM s")
    assert step.reasons[1] == "value of row #2, the last row of this row's frame"
    assert any("LAST_VALUE" in n and "end of the partition" in n for n in step.detail["notes"])
