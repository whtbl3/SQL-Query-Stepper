"""The HAVING step: every group with its result, like WHERE (spec 004)."""

from sqlstepper.steps import build_steps

BY_CUSTOMER = "SELECT customer_id, COUNT(*) FROM orders GROUP BY customer_id"


def having_step(steps):
    return next(s for s in steps if s.kind == "having")


def test_having_follows_group_by_and_lists_every_group(engine):
    steps = build_steps(engine, f"{BY_CUSTOMER} HAVING COUNT(*) > 1")
    assert [s.kind for s in steps] == ["from", "group", "having", "select"]
    group, having = steps[1], steps[2]
    assert having.label == "HAVING COUNT(*) > 1"
    assert having.columns == group.columns
    assert having.rows == group.rows
    assert having.row_status == ["kept", "removed", "removed", "removed"]
    assert having.reasons[0] == "2 > 1 là TRUE"
    assert having.reasons[1] == "1 > 1 là FALSE"
    assert steps[3].rows == [[1, 2]]


def test_null_aggregate_in_having(engine):
    having = having_step(build_steps(engine, f"{BY_CUSTOMER} HAVING MAX(customer_id) > 1"))
    assert having.reasons[3] == (
        "MAX(customer_id) là NULL, nên phép so sánh là NULL, không phải TRUE"
    )


def test_alias_and_aggregate_only_in_having(engine):
    steps = build_steps(
        engine,
        "SELECT customer_id, COUNT(*) AS n FROM orders GROUP BY customer_id "
        "HAVING n >= 1 AND SUM(order_id) > 3",
    )
    group, having = steps[1], steps[2]
    assert "SUM(order_id)" in group.columns
    assert having.detail["notes"] == ["n là COUNT(*) lấy từ SELECT"]
    assert having.detail["parts"] == ["n >= 1", "SUM(order_id) > 3"]
    # SUM(order_id): customer 1 → 1 + 2 = 3, customer 2 → 3, customer 3 → 4, NULL → 5.
    assert having.row_status == ["removed", "removed", "kept", "kept"]


def test_having_without_group_by(engine):
    steps = build_steps(engine, "SELECT COUNT(*) FROM orders HAVING COUNT(*) > 3")
    assert [s.kind for s in steps] == ["from", "group", "having", "select"]
    assert having_step(steps).row_status == ["kept"]


def test_scalar_subquery_in_having(engine):
    steps = build_steps(
        engine,
        f"{BY_CUSTOMER} HAVING COUNT(*) > (SELECT COUNT(*) FROM customers WHERE name = 'Bob')",
    )
    having = next(s for s in steps if s.kind == "having")
    assert having.label == "HAVING COUNT(*) > (subquery 1)"
