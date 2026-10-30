"""SQL highlight per step (spec 012)."""

import sqlglot
from sqlglot import exp

from sqlstepper.paths import resolve
from sqlstepper.steps import build_steps


def paths(engine, sql: str) -> list[tuple[str, str, exp.Expression]]:
    """Per step: its kind, scope and the node of the user's tree its path points at."""
    tree = sqlglot.parse_one(sql, read="duckdb")
    out = []
    for step in build_steps(engine, sql):
        node = resolve(tree, step._path)
        assert node is not None, (step.kind, step.scope, step._path)
        out.append((step.kind, step.scope or "main", node))
    return out


def test_paths_of_cte_steps(engine):
    sql = (
        "WITH big AS (SELECT * FROM orders WHERE order_id > 2) "
        "SELECT customer_id FROM big WHERE customer_id > 1"
    )
    found = paths(engine, sql)
    big = [n for k, s, n in found if s == "big"]
    main = [n for k, s, n in found if s == "main"]
    assert all(isinstance(n, exp.Select) and "order_id > 2" in n.sql() for n in big)
    assert all(n.args.get("with_") for n in main)


def test_paths_of_subquery_steps(engine):
    sql = (
        "SELECT name, (SELECT COUNT(*) FROM orders) FROM customers "
        "WHERE customer_id IN (SELECT customer_id FROM orders WHERE status = 'Completed')"
    )
    found = paths(engine, sql)
    by_scope = {s: n for k, s, n in found}
    assert "status" in by_scope["subquery 1 (WHERE)"].sql()
    assert by_scope["subquery 2 (SELECT)"].sql() == "SELECT COUNT(*) FROM orders"
    assert by_scope["main"].args.get("where")


def test_paths_of_correlated_steps(engine):
    sql = (
        "SELECT name FROM customers c WHERE EXISTS "
        "(SELECT 1 FROM orders o WHERE o.customer_id = c.customer_id)"
    )
    found = paths(engine, sql)
    per_row = next(n for k, s, n in found if k == "per_row")
    assert isinstance(per_row, exp.Exists)
    inner = [n for k, s, n in found if s.startswith("subquery 1") and k != "per_row"]
    assert inner and all(n.sql().startswith("SELECT 1 FROM orders") for n in inner)


def test_paths_of_set_operation_steps(engine):
    sql = (
        "SELECT customer_id FROM customers UNION SELECT customer_id FROM orders "
        "INTERSECT SELECT order_id FROM payments ORDER BY 1"
    )
    found = paths(engine, sql)
    by_scope = {s: n for k, s, n in found if s != "main"}
    assert by_scope["query 3"].sql() == "SELECT order_id FROM payments"
    combines = [n for k, s, n in found if k == "setop"]
    assert [type(n).__name__ for n in combines] == ["Intersect", "Union"]
    order = next(n for k, s, n in found if k == "order")
    assert isinstance(order, exp.Union)


def test_paths_of_derived_and_nested(engine):
    sql = (
        "WITH ids AS (SELECT customer_id FROM orders UNION SELECT customer_id FROM customers) "
        "SELECT n FROM (SELECT COUNT(*) AS n FROM ids) AS t"
    )
    found = paths(engine, sql)
    by_scope = {s: n for k, s, n in found}
    assert by_scope["query 2"].sql() == "SELECT customer_id FROM customers"
    assert by_scope["t"].sql() == "SELECT COUNT(*) AS n FROM ids"
