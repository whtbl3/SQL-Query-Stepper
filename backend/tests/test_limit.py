"""The LIMIT / OFFSET step (spec 006): which rows are skipped, kept or cut off, and why."""

import pytest

from sqlstepper.errors import UnsupportedFeature
from sqlstepper.steps import build_steps


def limit_step(engine, sql):
    return next(s for s in build_steps(engine, sql) if s.kind == "limit")


def test_offset_and_limit_mark_every_row(engine):
    steps = build_steps(engine, "SELECT name FROM customers ORDER BY customer_id LIMIT 2 OFFSET 1")
    assert [s.kind for s in steps] == ["from", "select", "order", "limit"]
    limit = steps[3]
    assert limit.label == "LIMIT 2 OFFSET 1"
    assert [r[0] for r in limit.rows] == ["Alice", "Bob", "Carol", "Dan"]
    assert limit.row_status == ["removed", "kept", "kept", "removed"]
    assert limit.reasons == ["bị OFFSET 1 bỏ qua", "được giữ", "được giữ", "vượt quá LIMIT 2"]
    assert limit.detail["previous_rows"] == [1, 2, 3, 4]


def test_offset_alone_and_limit_expression(engine):
    limit = limit_step(engine, "SELECT name FROM customers ORDER BY customer_id OFFSET 3")
    assert limit.label == "OFFSET 3"
    assert limit.row_status == ["removed", "removed", "removed", "kept"]
    limit = limit_step(engine, "SELECT name FROM customers ORDER BY customer_id LIMIT 1 + 1")
    assert limit.row_status == ["kept", "kept", "removed", "removed"]


def test_limit_without_order_by_warns(engine):
    limit = limit_step(engine, "SELECT name FROM customers LIMIT 2")
    assert any("không được đảm bảo" in n for n in limit.detail["notes"])


def test_limit_cutting_through_a_tie_warns(engine):
    # Cancelled ×2 then Completed ×3: LIMIT 3 keeps one of the three tied Completed rows.
    limit = limit_step(engine, "SELECT order_id, status FROM orders ORDER BY status LIMIT 3")
    assert any("dòng #3 và #4 bằng nhau" in n and "LIMIT giữ" in n for n in limit.detail["notes"])
    clean = limit_step(engine, "SELECT order_id, status FROM orders ORDER BY status LIMIT 2")
    assert not any("tie" in n for n in clean.detail["notes"])


def test_after_distinct_only_kept_rows_count(engine):
    limit = limit_step(engine, "SELECT DISTINCT status FROM orders LIMIT 1")
    assert limit.rows == [["Completed"], ["Cancelled"]]
    assert limit.row_status == ["kept", "removed"]
    assert limit.detail["previous_rows"] == [1, 2]


def test_limit_percent_is_unsupported(engine):
    with pytest.raises(UnsupportedFeature, match="LIMIT PERCENT"):
        build_steps(engine, "SELECT name FROM customers LIMIT 50 PERCENT")
