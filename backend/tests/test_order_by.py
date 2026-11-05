"""The ORDER BY step (spec 006): new order, previous position, sort keys, ties, NULLs."""

from sqlstepper.steps import build_steps


def order_step(engine, sql):
    return next(s for s in build_steps(engine, sql) if s.kind == "order")


def test_rows_in_new_order_with_previous_position(engine):
    steps = build_steps(engine, "SELECT name, customer_id FROM customers ORDER BY customer_id DESC")
    assert [s.kind for s in steps] == ["from", "select", "order"]
    order = steps[2]
    assert order.label == "ORDER BY customer_id DESC"
    assert [r[0] for r in order.rows] == ["Dan", "Carol", "Bob", "Alice"]
    assert order.detail["previous_rows"] == [4, 3, 2, 1]
    assert order.detail["sort_columns"] == [1]
    assert order.detail["ties"] == [False] * 4


def test_alias_and_position_name_output_columns(engine):
    order = order_step(
        engine, "SELECT name, customer_id * 10 AS score FROM customers ORDER BY score DESC"
    )
    assert order.detail["sort_columns"] == [1]
    assert order.rows[0] == ["Dan", 40]
    order = order_step(engine, "SELECT name, customer_id FROM customers ORDER BY 1 DESC")
    assert order.detail["sort_columns"] == [0]
    assert [r[0] for r in order.rows] == ["Dan", "Carol", "Bob", "Alice"]


def test_key_that_is_not_selected_is_shown_separately(engine):
    order = order_step(engine, "SELECT name FROM customers ORDER BY customer_id DESC")
    assert order.columns == ["name"]
    assert order.detail["sort_columns"] == []
    assert order.detail["extra"] == [{"header": "customer_id", "values": [4, 3, 2, 1]}]


def test_ties_are_marked_and_noted(engine):
    order = order_step(engine, "SELECT order_id, status FROM orders ORDER BY status")
    assert [r[1] for r in order.rows] == ["Cancelled"] * 2 + ["Completed"] * 3
    assert order.detail["ties"] == [True] * 5
    assert order.detail["tie_groups"] == [1, 1, 2, 2, 2]
    assert any("bằng nhau" in n for n in order.detail["notes"])


def test_nulls_go_last_even_descending_with_a_note(engine):
    order = order_step(engine, "SELECT order_id, customer_id FROM orders ORDER BY customer_id DESC")
    assert order.rows[-1] == [5, None]
    assert any("NULL cuối cùng" in n for n in order.detail["notes"])
    first = order_step(
        engine, "SELECT order_id, customer_id FROM orders ORDER BY customer_id DESC NULLS FIRST"
    )
    assert first.rows[0] == [5, None]
    assert not any("NULL cuối cùng" in n for n in first.detail["notes"])


def test_after_distinct_only_kept_rows_are_sorted(engine):
    steps = build_steps(engine, "SELECT DISTINCT status FROM orders ORDER BY status")
    assert [s.kind for s in steps] == ["from", "select", "distinct", "order"]
    order = steps[3]
    assert order.rows == [["Cancelled"], ["Completed"]]
    assert order.detail["previous_rows"] == [2, 1]


def test_grouped_query(engine):
    order = order_step(
        engine,
        "SELECT customer_id, COUNT(*) AS n FROM orders GROUP BY customer_id "
        "ORDER BY n DESC, customer_id",
    )
    assert order.rows[0] == [1, 2]
    assert order.rows[-1] == [None, 1]


def test_sort_columns_say_their_direction_and_rank(engine):
    from sqlstepper.steps import build_steps

    order = build_steps(
        engine, "SELECT order_id, status FROM orders ORDER BY status DESC, order_id"
    )[-1]
    assert order.detail["sort_columns"] == [1, 0]
    assert order.detail["sort_desc"] == [True, False]
    assert order.detail["sort_rank"] == [1, 2]
