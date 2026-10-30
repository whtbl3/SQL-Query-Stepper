"""Each step shows the part of the user's query that it has run so far, not our own query."""

from sqlstepper.steps import build_steps


def shown(engine, sql):
    return [(s.kind, s.sql) for s in build_steps(engine, sql)]


def test_single_table_steps(engine):
    sql = "SELECT order_id FROM orders WHERE status = 'Completed'"
    assert shown(engine, sql) == [
        ("from", "FROM orders"),
        ("where", "FROM orders WHERE status = 'Completed'"),
        ("select", sql),
    ]


def test_join_steps_are_cumulative(engine):
    steps = shown(
        engine,
        "SELECT * FROM customers c LEFT JOIN orders o ON c.customer_id = o.customer_id "
        "JOIN payments p ON o.order_id = p.order_id",
    )
    assert steps[0] == ("from", "FROM customers AS c")
    assert steps[1] == (
        "join",
        "FROM customers AS c LEFT JOIN orders AS o ON c.customer_id = o.customer_id",
    )
    assert steps[2][1].endswith("JOIN payments AS p ON o.order_id = p.order_id")


def test_group_and_having_steps(engine):
    steps = shown(
        engine, "SELECT customer_id, COUNT(*) FROM orders GROUP BY customer_id HAVING COUNT(*) > 1"
    )
    assert steps[1] == ("group", "FROM orders GROUP BY customer_id")
    assert steps[2] == ("having", "FROM orders GROUP BY customer_id HAVING COUNT(*) > 1")


def test_no_internal_names_are_shown(engine):
    for sql in [
        "SELECT * FROM customers c JOIN orders o ON c.customer_id = o.customer_id "
        "WHERE o.status = 'x'",
        "SELECT status, SUM(order_id) FROM orders GROUP BY ALL HAVING SUM(order_id) > 1",
    ]:
        for kind, text in shown(engine, sql):
            assert "__" not in text, (kind, text)


def test_tail_steps_add_their_clause(engine):
    sql = "SELECT DISTINCT status FROM orders ORDER BY status LIMIT 1"
    assert shown(engine, sql)[1:] == [
        ("select", "SELECT status FROM orders"),
        ("distinct", "SELECT DISTINCT status FROM orders"),
        ("order", "SELECT DISTINCT status FROM orders ORDER BY status"),
        ("limit", sql),
    ]
