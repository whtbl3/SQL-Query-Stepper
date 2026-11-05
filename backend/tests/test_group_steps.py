"""The GROUP BY step: one row per group, with its member rows (spec 004)."""

from sqlstepper.steps import build_steps


def group_step(engine, sql):
    return next(s for s in build_steps(engine, sql) if s.kind == "group")


def member_rows(step, group):
    return [m["row"] for m in step.detail["members"][group]]


def test_one_row_per_group_in_key_order(engine):
    steps = build_steps(engine, "SELECT customer_id, COUNT(*) FROM orders GROUP BY customer_id")
    assert [s.kind for s in steps] == ["from", "group", "select"]
    group = steps[1]
    assert group.label == "GROUP BY customer_id"
    assert group.columns == ["customer_id", "COUNT(*)"]
    assert group.rows == [[1, 2], [2, 1], [3, 1], [None, 1]]


def test_members_point_at_rows_of_the_previous_step(engine):
    group = group_step(engine, "SELECT customer_id, COUNT(*) FROM orders GROUP BY customer_id")
    assert member_rows(group, 0) == [1, 2]
    assert group.detail["member_columns"] == ["order_id", "customer_id", "status"]
    assert group.detail["members"][0][1]["values"] == [2, 1, "Cancelled"]
    assert member_rows(group, 3) == [5]


def test_null_keys_are_noted(engine):
    group = group_step(engine, "SELECT customer_id, COUNT(*) FROM orders GROUP BY customer_id")
    assert "các khóa NULL được gộp chung một nhóm" in group.detail["notes"]


def test_after_where_only_kept_rows_are_members(engine):
    steps = build_steps(
        engine,
        "SELECT customer_id, COUNT(*) FROM orders WHERE status = 'Completed' GROUP BY customer_id",
    )
    assert [s.kind for s in steps] == ["from", "where", "group", "select"]
    group = steps[2]
    assert group.rows == [[1, 1], [3, 1], [None, 1]]
    # Row numbers refer to the WHERE step, which still lists the removed rows.
    assert [member_rows(group, g) for g in range(3)] == [[1], [4], [5]]


def test_after_a_join(engine):
    steps = build_steps(
        engine,
        "SELECT o.customer_id, COUNT(*), SUM(p.amount) FROM orders o "
        "LEFT JOIN payments p ON o.order_id = p.order_id GROUP BY o.customer_id",
    )
    assert [s.kind for s in steps] == ["from", "join", "group", "select"]
    group = steps[2]
    assert group.columns == ["o.customer_id", "COUNT(*)", "SUM(p.amount)"]
    assert group.rows[0] == [1, 3, 25.5]  # order 1 has two payments, order 2 none
    assert group.detail["member_columns"] == steps[1].columns
    assert len(group.detail["members"][0]) == 3


def test_no_group_by_is_one_group(engine):
    group = group_step(engine, "SELECT COUNT(*), MAX(order_id) FROM orders")
    assert group.label == "AGGREGATE COUNT(*), MAX(order_id)"
    assert group.rows == [[5, 5]]
    assert member_rows(group, 0) == [1, 2, 3, 4, 5]
    assert "không có GROUP BY: mọi dòng gộp thành một nhóm" in group.detail["notes"]


def test_empty_input_without_group_by_still_gives_one_row(engine):
    group = group_step(engine, "SELECT COUNT(*), SUM(order_id) FROM orders WHERE order_id > 99")
    assert group.rows == [[0, None]]
    assert group.detail["members"] == [[]]
    assert any("vẫn trả về một dòng" in n for n in group.detail["notes"])


def test_empty_input_with_group_by_gives_no_groups(engine):
    group = group_step(
        engine, "SELECT status, COUNT(*) FROM orders WHERE order_id > 99 GROUP BY status"
    )
    assert group.rows == []
    assert "không có dòng nào, nên không có nhóm nào" in group.detail["notes"]


def test_group_by_all_and_alias(engine):
    group = group_step(engine, "SELECT status, COUNT(*) AS n FROM orders GROUP BY ALL")
    assert group.label == "GROUP BY ALL → status"
    assert group.rows == [["Cancelled", 2], ["Completed", 3]]
    group = group_step(engine, "SELECT customer_id * 10 AS k, COUNT(*) FROM orders GROUP BY k")
    assert group.columns == ["customer_id * 10", "COUNT(*)"]


def test_hidden_columns_never_shown(engine):
    group = group_step(engine, "SELECT status, SUM(order_id) FROM orders GROUP BY status")
    assert not any(c.startswith("__") for c in group.columns)


def test_inputs_per_member_row(engine):
    group = group_step(
        engine,
        "SELECT o.customer_id, COUNT(*), SUM(p.amount) FROM orders o "
        "LEFT JOIN payments p ON o.order_id = p.order_id GROUP BY o.customer_id",
    )
    # Per group, per aggregate: the value each member row passed in (1 for COUNT(*)).
    assert group.detail["inputs"][0] == [[1, 1, 1], [20.5, 5.0, None]]
    assert group.detail["passed"][0] == [None, None]


def test_filter_says_which_member_rows_passed(engine):
    group = group_step(engine, "SELECT SUM(order_id) FILTER (WHERE order_id > 3) FROM orders")
    # Every member row's input, and whether it passed FILTER (spec 004, user review).
    assert group.detail["inputs"][0] == [[1, 2, 3, 4, 5]]
    assert group.detail["passed"][0] == [[False, False, False, True, True]]
    assert group.detail["calculations"][0] == [
        "SUM(order_id) FILTER(WHERE order_id > 3) = 4 + 5 = 9 (FILTER giữ 2 trong 5 dòng)"
    ]


def test_count_star_filter_counts_the_rows_that_passed(engine):
    group = group_step(
        engine,
        "SELECT status, COUNT(*), COUNT(*) FILTER (WHERE customer_id > 1) "
        "FROM orders GROUP BY status",
    )
    # Cancelled: orders 2 (customer 1) and 3 (customer 2) → one passes.
    assert group.rows[0] == ["Cancelled", 2, 1]
    assert group.detail["inputs"][0] == [[1, 1], [1, 1]]  # COUNT(*) reads 1 per row
    assert group.detail["passed"][0] == [None, [False, True]]
    assert group.detail["calculations"][0][1] == (
        "COUNT(*) FILTER(WHERE customer_id > 1) = 1 dòng (FILTER giữ 1 trong 2 dòng)"
    )


def test_aggregate_uses_name_where_each_aggregate_appears(engine):
    group = group_step(
        engine,
        "SELECT status, COUNT(*) AS n, ROUND(100.0 * COUNT(*) FILTER (WHERE order_id > 2) "
        "/ COUNT(*), 1) AS pct FROM orders GROUP BY status HAVING COUNT(*) > 1",
    )
    assert group.detail["aggregates"] == [
        "COUNT(*)",
        "COUNT(*) FILTER(WHERE order_id > 2)",
    ]
    # Output columns and clauses are told apart, so an alias like `deliveries` is not
    # mistaken for the table of the same name.
    assert group.detail["aggregate_uses"] == [
        [
            {"kind": "column", "name": "n"},
            {"kind": "column", "name": "pct"},
            {"kind": "clause", "name": "HAVING"},
        ],
        [{"kind": "column", "name": "pct"}],
    ]


def test_columns_read_by_keys_and_aggregates_single_table(engine):
    group = group_step(
        engine,
        "SELECT status, COUNT(*), SUM(order_id), MAX(customer_id) FROM orders GROUP BY status",
    )
    assert group.detail["key_columns"] == ["status"]
    assert group.detail["aggregate_columns"] == [[], ["order_id"], ["customer_id"]]


def test_columns_read_after_a_join(engine):
    group = group_step(
        engine,
        "SELECT o.customer_id, COUNT(*), SUM(amount) FROM orders o "
        "LEFT JOIN payments p ON o.order_id = p.order_id GROUP BY o.customer_id",
    )
    # Unqualified `amount` is found as the only *.amount member column.
    assert group.detail["key_columns"] == ["o.customer_id"]
    assert group.detail["aggregate_columns"] == [[], ["p.amount"]]


def test_expression_reads_every_column_it_uses(engine):
    group = group_step(engine, "SELECT SUM(order_id * customer_id) FROM orders")
    assert group.detail["aggregate_columns"] == [["order_id", "customer_id"]]
