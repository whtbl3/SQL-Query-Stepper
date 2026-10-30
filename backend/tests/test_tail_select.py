"""The SELECT step: output columns computed for every row of the step before (spec 006)."""

from sqlstepper.steps import build_steps


def select_step(engine, sql):
    return next(s for s in build_steps(engine, sql) if s.kind == "select")


def test_output_columns_and_where_they_come_from(engine):
    step = select_step(engine, "SELECT name, customer_id * 10 AS score FROM customers")
    assert step.columns == ["name", "score"]
    assert step.rows == [["Alice", 10], ["Bob", 20], ["Carol", 30], ["Dan", 40]]
    assert step.detail["previous_rows"] == [1, 2, 3, 4]
    assert step.detail["expressions"] == [None, "score ← customer_id * 10"]


def test_star(engine):
    step = select_step(engine, "SELECT * FROM orders")
    assert step.columns == ["order_id", "customer_id", "status"]
    assert step.detail["previous_rows"] == [1, 2, 3, 4, 5]
    assert step.detail["expressions"] == [None, None, None]


def test_rows_after_where_point_at_the_where_step(engine):
    step = select_step(engine, "SELECT order_id FROM orders WHERE status = 'Completed'")
    assert step.rows == [[1], [4], [5]]
    assert step.detail["previous_rows"] == [1, 4, 5]


def test_join_query(engine):
    steps = build_steps(
        engine,
        "SELECT c.name, o.status FROM customers c LEFT JOIN orders o "
        "ON c.customer_id = o.customer_id",
    )
    join, select = steps[1], steps[2]
    assert select.columns == ["name", "status"]
    assert len(select.rows) == len(join.rows) == 5
    assert select.detail["previous_rows"] == [1, 2, 3, 4, 5]
    assert select.rows[4] == ["Dan", None]


def test_join_star_keeps_duplicate_column_names(engine):
    step = select_step(
        engine, "SELECT * FROM customers c JOIN orders o ON c.customer_id = o.customer_id"
    )
    assert step.columns == ["customer_id", "name", "order_id", "customer_id", "status"]
    assert len(step.rows) == 4


def test_grouped_query_points_at_groups(engine):
    steps = build_steps(
        engine,
        "SELECT customer_id, COUNT(*) AS n FROM orders GROUP BY customer_id HAVING COUNT(*) >= 1",
    )
    assert [s.kind for s in steps] == ["from", "group", "having", "select"]
    select = steps[3]
    assert select.columns == ["customer_id", "n"]
    assert select.rows == [[1, 2], [2, 1], [3, 1], [None, 1]]
    assert select.detail["previous_rows"] == [1, 2, 3, 4]
    assert select.detail["expressions"] == [None, "n ← COUNT(*)"]


def test_same_name_twice(engine):
    step = select_step(engine, "SELECT name, name FROM customers")
    assert step.columns == ["name", "name"]
    assert step.rows[0] == ["Alice", "Alice"]


def test_no_internal_columns_leak(engine):
    step = select_step(engine, "SELECT * FROM orders WHERE order_id > 1")
    assert not any(c.startswith("__") for c in step.columns)
