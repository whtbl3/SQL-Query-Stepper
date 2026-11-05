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
    assert step.reasons[5] == "SUM(x) = 7: giá trị duy nhất (bỏ qua 1 NULL)"


def test_default_frame_text_and_tie_note(engine_s):
    step = step_of(engine_s, "SELECT id, SUM(x) OVER (PARTITION BY g ORDER BY x) FROM s")
    assert step.detail["frame_text"] == (
        "từ đầu phân vùng đến dòng này, cộng các dòng bằng nó (frame RANGE mặc định)"
    )
    assert any("bằng dòng hiện tại" in n and "cùng một giá trị" in n for n in step.detail["notes"])


def test_whole_partition_and_explicit_frames(engine_s):
    step = step_of(engine_s, "SELECT id, SUM(x) OVER (PARTITION BY g) FROM s")
    assert step.detail["frame_text"] == "cả phân vùng"
    assert step.detail["notes"] == []
    step = step_of(
        engine_s,
        "SELECT id, AVG(x) OVER (ORDER BY id ROWS BETWEEN 1 PRECEDING AND 1 FOLLOWING) FROM s",
    )
    assert step.detail["frame_text"] == "ROWS từ 1 dòng trước đến 1 dòng sau dòng này"


def test_ranking_functions(engine_s):
    w = "OVER (PARTITION BY g ORDER BY x)"
    step = step_of(engine_s, f"SELECT id, ROW_NUMBER() {w} FROM s")
    assert step.reasons[3] == "dòng 4/4 trong phân vùng của nó"
    assert step.detail["frame_text"] == "frame không áp dụng cho ROW_NUMBER"
    step = step_of(engine_s, f"SELECT id, RANK() {w} FROM s")
    assert step.reasons[3] == "RANK 3: có 2 dòng đứng trước; các dòng bằng nhau chung một hạng"
    step = step_of(engine_s, f"SELECT id, DENSE_RANK() {w} FROM s")
    assert step.reasons[3] == "DENSE_RANK 3: có 2 giá trị khác nhau đứng trước"


def test_lag_and_lead(engine_s):
    step = step_of(engine_s, "SELECT id, LAG(x) OVER (PARTITION BY g ORDER BY id) FROM s")
    # Partition a by id: 1, 2, 3, 4.
    assert step.reasons[0] == "không có dòng 1 trước trong phân vùng này → NULL"
    assert step.reasons[1] == "giá trị của dòng #1 (1 dòng trước)"
    step = step_of(engine_s, "SELECT id, LEAD(x, 2, 0) OVER (PARTITION BY g ORDER BY id) FROM s")
    assert step.reasons[0] == "giá trị của dòng #3 (2 dòng sau)"
    assert step.reasons[3] == "không có dòng 2 sau trong phân vùng này → mặc định 0"


def test_last_value_trap(engine_s):
    step = step_of(engine_s, "SELECT id, LAST_VALUE(x) OVER (PARTITION BY g ORDER BY x) FROM s")
    assert step.reasons[1] == "giá trị của dòng #2, dòng cuối của frame của dòng này"
    assert any("LAST_VALUE" in n and "cuối phân vùng" in n for n in step.detail["notes"])
