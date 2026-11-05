"""The DISTINCT step (spec 006): duplicates are removed, NULLs count as equal."""

from sqlstepper.engine import Engine, ParsedTable
from sqlstepper.steps import build_steps


def step_of(engine, sql, kind="distinct"):
    return next(s for s in build_steps(engine, sql) if s.kind == kind)


def test_duplicates_are_removed_with_the_row_they_repeat(engine):
    steps = build_steps(engine, "SELECT DISTINCT status FROM orders")
    assert [s.kind for s in steps] == ["from", "select", "distinct"]
    distinct = steps[2]
    assert distinct.label == "DISTINCT"
    # SELECT rows: Completed, Cancelled, Cancelled, Completed, Completed
    assert distinct.rows == steps[1].rows
    assert distinct.row_status == ["kept", "kept", "removed", "removed", "removed"]
    assert distinct.reasons == [None, None, "giống dòng #2", "giống dòng #1", "giống dòng #1"]


def test_nulls_count_as_equal_with_a_note():
    engine = Engine()
    engine.load_tables([ParsedTable("t", ["x"], [["1"], [None], [None], ["1"]])])
    distinct = step_of(engine, "SELECT DISTINCT x FROM t")
    assert distinct.row_status == ["kept", "kept", "removed", "removed"]
    assert distinct.reasons[2] == "giống dòng #2"
    assert any("coi các NULL là bằng nhau" in n for n in distinct.detail["notes"])


def test_no_null_note_without_merged_nulls(engine):
    distinct = step_of(engine, "SELECT DISTINCT status FROM orders")
    assert distinct.detail["notes"] == []


def test_distinct_on_keeps_the_first_row_in_order_by_order(engine):
    distinct = step_of(
        engine,
        "SELECT DISTINCT ON (status) status, order_id FROM orders ORDER BY status, order_id DESC",
    )
    assert distinct.label == "DISTINCT ON (status)"
    # Completed: orders 1, 4, 5 → 5 comes first by order_id DESC. Cancelled: 2, 3 → 3.
    kept = [row for row, st in zip(distinct.rows, distinct.row_status, strict=True) if st == "kept"]
    assert sorted(kept) == [["Cancelled", 3], ["Completed", 5]]
    assert distinct.reasons[0] == "dòng #5 đứng trước với cùng status"


def test_distinct_on_without_order_by_warns(engine):
    distinct = step_of(engine, "SELECT DISTINCT ON (status) status, order_id FROM orders")
    assert any("không được đảm bảo" in n for n in distinct.detail["notes"])
