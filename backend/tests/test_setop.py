"""Set operations (spec 011): each query its own group, then one combine step per operator."""

import duckdb
import pytest

from sqlstepper.errors import NotSelect, UnsupportedFeature
from sqlstepper.steps import build_steps

ORDERS_IDS = "SELECT customer_id FROM orders"  # 1, 1, 2, 3, NULL
CUSTOMER_IDS = "SELECT customer_id FROM customers"  # 1, 2, 3, 4


def test_every_part_must_be_a_select(engine):
    with pytest.raises((NotSelect, UnsupportedFeature)):
        build_steps(engine, f"{ORDERS_IDS} UNION (PIVOT orders ON status USING count(*))")


def test_a_values_part_is_a_select_over_a_list(engine):
    # VALUES lists are supported since the VALUES fix; sqlglot reads them as SELECT * FROM.
    last = build_steps(engine, f"{ORDERS_IDS} UNION VALUES (7)")[-1]
    assert [7] in last.rows


def test_files_stay_blocked_in_any_part(engine):
    with pytest.raises(duckdb.Error, match="(?i)permission"):
        build_steps(engine, f"{ORDERS_IDS} UNION SELECT * FROM read_csv('/etc/passwd')")


def test_union_by_name_is_unsupported(engine):
    with pytest.raises(UnsupportedFeature, match="BY NAME"):
        build_steps(engine, f"{ORDERS_IDS} UNION BY NAME {CUSTOMER_IDS}")


def test_a_part_without_from_is_one_select_step(engine):
    # SELECT without FROM is supported since spec 021 (it was rejected before).
    steps = build_steps(engine, f"{ORDERS_IDS} UNION SELECT 9")
    assert [s.kind for s in steps if s.scope == "query 2"] == ["select"]
    assert [9] in steps[-1].rows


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
    assert any("giữ mọi dòng" in n for n in last.detail["notes"])


def test_union_removes_rows_equal_to_an_earlier_row(engine):
    last = combine(build_steps(engine, f"{ORDERS_IDS} UNION {CUSTOMER_IDS}"))
    assert last.row_status == [
        *["kept", "removed", "kept", "kept", "kept"],
        *["removed", "removed", "removed", "kept"],
    ]
    assert last.reasons[1] == "giống dòng #1"
    assert last.reasons[5:8] == ["giống dòng #1", "giống dòng #3", "giống dòng #4"]
    assert any("dòng đầu tiên theo thứ tự viết" in n for n in last.detail["notes"])


def test_intersect_keeps_left_rows_the_right_side_has(engine):
    last = combine(build_steps(engine, f"{ORDERS_IDS} INTERSECT {CUSTOMER_IDS}"))
    assert last.row_status[:5] == ["kept", "removed", "kept", "kept", "removed"]
    assert last.reasons[0] == "query 2 cũng có dòng này (dòng #6)"
    assert last.reasons[1] == "giống dòng #1"
    assert last.reasons[4] == "query 2 không có dòng nào bằng"
    assert last.row_status[5:] == ["removed"] * 4
    assert last.reasons[5] == "bằng dòng #1; INTERSECT trả về dòng của bên trái"
    assert last.reasons[8] == "query 1 không có dòng nào bằng"


def test_except_keeps_left_rows_the_right_side_lacks(engine):
    last = combine(build_steps(engine, f"{CUSTOMER_IDS} EXCEPT {ORDERS_IDS}"))
    assert last.row_status[:4] == ["removed", "removed", "removed", "kept"]
    assert last.reasons[0] == "query 2 có một dòng bằng (#5)"
    assert last.reasons[3] == "query 2 không có dòng nào bằng"
    assert last.reasons[4] == "bớt dòng #1 (và các bản của nó) khỏi query 1"
    assert last.reasons[8] == "query 1 không có dòng nào bằng, nên không bớt gì"


def test_intersect_all_counts_copies(engine):
    last = combine(build_steps(engine, f"{ORDERS_IDS} INTERSECT ALL {CUSTOMER_IDS}"))
    assert last.row_status[:5] == ["kept", "removed", "kept", "kept", "removed"]
    assert last.reasons[1] == "bản 2/2 ở bên trái; query 2 có 1 bản, nên nó bị loại"


def test_except_all_counts_copies(engine):
    last = combine(build_steps(engine, f"{ORDERS_IDS} EXCEPT ALL {CUSTOMER_IDS}"))
    assert last.row_status[:5] == ["removed", "kept", "removed", "removed", "kept"]
    assert last.reasons[1] == "bản 2/2 ở bên trái; query 2 bớt 1 bản, nên nó được giữ"
    assert last.reasons[5] == "bớt một bản của dòng #1 khỏi query 1"


def test_nulls_count_as_equal(engine):
    last = combine(build_steps(engine, f"{ORDERS_IDS} UNION SELECT NULL FROM customers"))
    assert last.reasons[5:] == ["giống dòng #5"] * 4
    assert any("coi các NULL là bằng nhau" in n for n in last.detail["notes"])


def test_columns_match_by_position_and_keep_the_first_names(engine):
    last = combine(
        build_steps(
            engine, "SELECT order_id AS id FROM orders UNION SELECT customer_id FROM customers"
        )
    )
    assert last.columns == ["id"]
    assert any("theo vị trí" in n and "id ↔ customer_id" in n for n in last.detail["notes"])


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


def test_order_by_and_limit_apply_to_the_whole_result(engine):
    steps = build_steps(
        engine, f"{ORDERS_IDS} UNION {CUSTOMER_IDS} ORDER BY customer_id DESC LIMIT 2"
    )
    assert [s.kind for s in steps[-3:]] == ["setop", "order", "limit"]
    order, limit = steps[-2], steps[-1]
    assert order.scope is None and limit.scope is None
    assert order.label == "ORDER BY customer_id DESC"
    assert [r[0] for r in order.rows] == [4, 3, 2, 1, None]
    # Linked back to the combine step's rows: 4 is row #9 there, NULL row #5.
    assert order.detail["previous_rows"] == [9, 4, 3, 1, 5]
    assert [r[0] for r, st in zip(limit.rows, limit.row_status, strict=True) if st == "kept"] == [
        4,
        3,
    ]
    assert "UNION" in order.sql and "LIMIT" not in order.sql
    assert not any("order of the result" in n for n in steps[-3].detail["notes"])


def test_order_by_position(engine):
    order = build_steps(engine, f"{CUSTOMER_IDS} UNION ALL {ORDERS_IDS} ORDER BY 1")[-1]
    assert [r[0] for r in order.rows] == [1, 1, 1, 2, 2, 3, 3, 4, None]


def test_without_order_by_the_order_is_not_guaranteed(engine):
    last = build_steps(engine, f"{ORDERS_IDS} UNION {CUSTOMER_IDS}")[-1]
    assert any("thứ tự của kết quả không được đảm bảo" in n for n in last.detail["notes"])


def test_a_parenthesised_query_keeps_its_own_limit(engine):
    steps = build_steps(
        engine, f"({ORDERS_IDS} ORDER BY customer_id LIMIT 1) UNION ALL {CUSTOMER_IDS}"
    )
    assert [s.kind for s in steps if s.scope == "query 1"] == ["from", "select", "order", "limit"]
    assert [r[0] for r in combine(steps).rows] == [1, 1, 2, 3, 4]


def test_order_by_on_a_parenthesised_set_operation_is_unsupported(engine):
    with pytest.raises(UnsupportedFeature, match="parenthesised set operation"):
        build_steps(
            engine,
            f"{CUSTOMER_IDS} UNION ({ORDERS_IDS} UNION {ORDERS_IDS} LIMIT 1)",
        )


def test_parts_that_do_not_fit_give_duckdbs_error(engine):
    with pytest.raises(duckdb.Error, match="(?i)number of result columns|same number"):
        build_steps(engine, f"{ORDERS_IDS} UNION SELECT customer_id, name FROM customers")


def test_set_operation_inside_a_cte(engine):
    steps = build_steps(
        engine,
        f"WITH ids AS ({ORDERS_IDS} UNION {CUSTOMER_IDS}) SELECT COUNT(*) AS n FROM ids",
    )
    setop = next(s for s in steps if s.kind == "setop")
    assert setop.scope == "ids"
    assert setop.detail["cte_result"]["name"] == "ids"
    assert [s.scope for s in steps if s.kind == "from"][:2] == ["query 1", "query 2"]
    assert steps[-1].rows == [[5]]


def test_set_operation_in_a_main_query_with_ctes(engine):
    steps = build_steps(
        engine,
        "WITH big AS (SELECT * FROM orders WHERE order_id > 2) "
        "SELECT customer_id FROM big UNION SELECT customer_id FROM customers",
    )
    assert [s.scope for s in steps if s.kind == "setop"] == [None]
    kept = [
        r[0] for r, st in zip(steps[-1].rows, steps[-1].row_status, strict=True) if st == "kept"
    ]
    assert sorted(kept, key=lambda v: (v is None, v)) == [1, 2, 3, 4, None]


def test_set_operation_inside_subqueries(engine):
    steps = build_steps(
        engine,
        "SELECT name FROM customers WHERE customer_id IN "
        "(SELECT customer_id FROM orders INTERSECT SELECT order_id FROM payments)",
    )
    setop = next(s for s in steps if s.kind == "setop")
    assert setop.scope == "subquery 1 (WHERE)"
    assert setop.detail["cte_result"]["returns"]["values"] == [1]
    assert steps[-1].rows == [["Alice"]]

    derived = build_steps(
        engine,
        f"SELECT COUNT(*) AS n FROM ({ORDERS_IDS} UNION ALL {CUSTOMER_IDS}) AS ids",
    )
    assert next(s for s in derived if s.kind == "setop").scope == "ids"
    assert derived[-1].rows == [[9]]


def test_set_operation_in_a_correlated_subquery_is_unsupported(engine):
    with pytest.raises(UnsupportedFeature, match="set operation in a correlated subquery"):
        build_steps(
            engine,
            "SELECT name FROM customers c WHERE EXISTS (SELECT 1 FROM orders o "
            "WHERE o.customer_id = c.customer_id UNION SELECT 1 FROM payments)",
        )


def test_rows_say_whether_the_other_side_has_them(engine):
    last = combine(build_steps(engine, f"{ORDERS_IDS} INTERSECT {CUSTOMER_IDS}"))
    # orders: 1, 1, 2, 3, NULL; customers: 1, 2, 3, 4
    assert last.detail["set_op"]["other"] == [True, True, True, True, False] + [
        True,
        True,
        True,
        False,
    ]
