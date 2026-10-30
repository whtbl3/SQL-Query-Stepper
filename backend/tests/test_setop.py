"""Set operations (spec 011): each query its own group, then one combine step per operator."""

import duckdb
import pytest

from sqlstepper.errors import NotSelect, UnsupportedFeature
from sqlstepper.steps import build_steps

ORDERS_IDS = "SELECT customer_id FROM orders"  # 1, 1, 2, 3, NULL
CUSTOMER_IDS = "SELECT customer_id FROM customers"  # 1, 2, 3, 4


def test_every_part_must_be_a_select(engine):
    with pytest.raises((NotSelect, UnsupportedFeature)):
        build_steps(engine, f"{ORDERS_IDS} UNION VALUES (1)")


def test_files_stay_blocked_in_any_part(engine):
    with pytest.raises(duckdb.Error, match="(?i)permission"):
        build_steps(engine, f"{ORDERS_IDS} UNION SELECT * FROM read_csv('/etc/passwd')")


def test_union_by_name_is_unsupported(engine):
    with pytest.raises(UnsupportedFeature, match="BY NAME"):
        build_steps(engine, f"{ORDERS_IDS} UNION BY NAME {CUSTOMER_IDS}")


def test_a_part_without_from_is_named(engine):
    with pytest.raises(UnsupportedFeature, match="SELECT without FROM"):
        build_steps(engine, f"{ORDERS_IDS} UNION SELECT 9")


def combine(steps):
    return next(s for s in reversed(steps) if s.kind == "setop")


def test_each_query_is_a_group_then_the_combine_step(engine):
    steps = build_steps(engine, f"{ORDERS_IDS} UNION ALL {CUSTOMER_IDS}")
    assert [(s.kind, s.scope) for s in steps] == [
        ("from", "query 1"),
        ("select", "query 1"),
        ("from", "query 2"),
        ("select", "query 2"),
        ("setop", None),
    ]
    assert steps[1].detail["cte_result"]["name"] == "query 1"
    assert steps[1].detail["cte_result"]["read_by"] == ["UNION ALL"]
    last = steps[-1]
    assert last.label == "UNION ALL"
    assert last.columns == ["customer_id"]
    assert [r[0] for r in last.rows] == [1, 1, 2, 3, None, 1, 2, 3, 4]
    assert last.row_status == ["kept"] * 9
    assert last.detail["set_op"]["sides"] == [0] * 5 + [1] * 4
    assert last.detail["set_op"]["inputs"] == [
        {"name": "query 1", "rows": 5},
        {"name": "query 2", "rows": 4},
    ]
    assert any("keeps every row" in n for n in last.detail["notes"])


def test_union_removes_rows_equal_to_an_earlier_row(engine):
    last = combine(build_steps(engine, f"{ORDERS_IDS} UNION {CUSTOMER_IDS}"))
    assert last.row_status == [
        *["kept", "removed", "kept", "kept", "kept"],
        *["removed", "removed", "removed", "kept"],
    ]
    assert last.reasons[1] == "same as row #1"
    assert last.reasons[5:8] == ["same as row #1", "same as row #3", "same as row #4"]
    assert any("first in written order" in n for n in last.detail["notes"])


def test_intersect_keeps_left_rows_the_right_side_has(engine):
    last = combine(build_steps(engine, f"{ORDERS_IDS} INTERSECT {CUSTOMER_IDS}"))
    assert last.row_status[:5] == ["kept", "removed", "kept", "kept", "removed"]
    assert last.reasons[0] == "query 2 has it too (row #6)"
    assert last.reasons[1] == "same as row #1"
    assert last.reasons[4] == "query 2 has no equal row"
    assert last.row_status[5:] == ["removed"] * 4
    assert last.reasons[5] == "equal to row #1; INTERSECT returns the left side's row"
    assert last.reasons[8] == "query 1 has no equal row"


def test_except_keeps_left_rows_the_right_side_lacks(engine):
    last = combine(build_steps(engine, f"{CUSTOMER_IDS} EXCEPT {ORDERS_IDS}"))
    assert last.row_status[:4] == ["removed", "removed", "removed", "kept"]
    assert last.reasons[0] == "query 2 has an equal row (#5)"
    assert last.reasons[3] == "query 2 has no equal row"
    assert last.reasons[4] == "removes row #1 (and its copies) from query 1"
    assert last.reasons[8] == "query 1 has no equal row, so it removes nothing"


def test_intersect_all_counts_copies(engine):
    last = combine(build_steps(engine, f"{ORDERS_IDS} INTERSECT ALL {CUSTOMER_IDS}"))
    assert last.row_status[:5] == ["kept", "removed", "kept", "kept", "removed"]
    assert last.reasons[1] == "copy 2 of 2 on the left; query 2 has 1 copy, so it is removed"


def test_except_all_counts_copies(engine):
    last = combine(build_steps(engine, f"{ORDERS_IDS} EXCEPT ALL {CUSTOMER_IDS}"))
    assert last.row_status[:5] == ["removed", "kept", "removed", "removed", "kept"]
    assert last.reasons[1] == "copy 2 of 2 on the left; query 2 removes 1 copy, so it is kept"
    assert last.reasons[5] == "removes one copy of row #1 from query 1"


def test_nulls_count_as_equal(engine):
    last = combine(build_steps(engine, f"{ORDERS_IDS} UNION SELECT NULL FROM customers"))
    assert last.reasons[5:] == ["same as row #5"] * 4
    assert any("NULLs as equal" in n for n in last.detail["notes"])


def test_columns_match_by_position_and_keep_the_first_names(engine):
    last = combine(
        build_steps(
            engine, "SELECT order_id AS id FROM orders UNION SELECT customer_id FROM customers"
        )
    )
    assert last.columns == ["id"]
    assert any("by position" in n and "id ↔ customer_id" in n for n in last.detail["notes"])


def test_intersect_is_applied_first(engine):
    steps = build_steps(
        engine,
        f"{CUSTOMER_IDS} UNION {ORDERS_IDS} INTERSECT SELECT order_id FROM payments",
    )
    combines = [s for s in steps if s.kind == "setop"]
    assert [s.label for s in combines] == ["INTERSECT", "UNION"]
    assert [i["name"] for i in combines[0].detail["set_op"]["inputs"]] == ["query 2", "query 3"]
    assert [i["name"] for i in combines[1].detail["set_op"]["inputs"]] == [
        "query 1",
        "query 2 INTERSECT query 3",
    ]
    assert combines[0].detail["cte_result"]["read_by"] == ["UNION"]
    assert "cte_result" not in combines[1].detail
    assert [s.scope for s in steps if s.kind == "from"] == ["query 1", "query 2", "query 3"]


def test_no_temp_table_names_reach_the_user(engine):
    import json
    from dataclasses import asdict

    steps = build_steps(engine, f"{ORDERS_IDS} UNION {CUSTOMER_IDS} ORDER BY 1 LIMIT 2")
    assert "__set_" not in json.dumps([asdict(s) for s in steps], default=str)
