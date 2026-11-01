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


def shown(engine, sql: str) -> list[tuple[str, str, list[str], list[str], list[str]]]:
    """Per step: kind, scope, and the text of its main, reads and context spans."""
    out = []
    for step in build_steps(engine, sql):
        h = step.highlight or {"main": [], "reads": [], "context": []}
        out.append(
            (
                step.kind,
                step.scope or "main",
                *([sql[a:b] for a, b in h[part]] for part in ("main", "reads", "context")),
            )
        )
    return out


def mains(engine, sql: str) -> dict[str, list[str]]:
    return {f"{k}:{s}": m for k, s, m, _, _ in shown(engine, sql)}


def test_each_clause_of_a_query(engine):
    sql = (
        "SELECT DISTINCT c.name, COUNT(*) AS n FROM customers c "
        "LEFT JOIN orders o ON o.customer_id = c.customer_id "
        "WHERE c.customer_id < 4 GROUP BY c.name HAVING COUNT(*) >= 0 "
        "ORDER BY n DESC, c.name LIMIT 3 OFFSET 1"
    )
    assert [(k, m) for k, _, m, _, _ in shown(engine, sql)] == [
        ("from", ["FROM customers c"]),
        ("join", ["LEFT JOIN orders o ON o.customer_id = c.customer_id"]),
        ("where", ["WHERE c.customer_id < 4"]),
        ("group", ["GROUP BY c.name"]),
        ("having", ["HAVING COUNT(*) >= 0"]),
        ("select", ["SELECT DISTINCT c.name, COUNT(*) AS n"]),
        ("distinct", ["DISTINCT"]),
        ("order", ["ORDER BY n DESC, c.name"]),
        ("limit", ["LIMIT 3 OFFSET 1"]),
    ]


def test_group_by_reads_its_aggregates(engine):
    sql = (
        "SELECT customer_id, COUNT(*) AS n, SUM(order_id + 1) FROM orders "
        "GROUP BY customer_id HAVING MAX(order_id) > 0"
    )
    group = next(r for r in shown(engine, sql) if r[0] == "group")
    assert group[3] == ["COUNT(*)", "SUM(order_id + 1)", "MAX(order_id)"]


def test_window_step_marks_its_functions(engine):
    sql = (
        "SELECT order_id, SUM(order_id) OVER (PARTITION BY customer_id) AS s, "
        "ROW_NUMBER() OVER (ORDER BY order_id) AS r FROM orders"
    )
    windows = [m for k, _, m, _, _ in shown(engine, sql) if k == "window"]
    assert windows == [
        ["SUM(order_id) OVER (PARTITION BY customer_id)"],
        ["ROW_NUMBER() OVER (ORDER BY order_id)"],
    ]


def test_steps_inside_a_cte_and_the_same_keyword_twice(engine):
    sql = (
        "WITH big AS (SELECT * FROM orders WHERE order_id > 2)\n"
        "SELECT customer_id FROM big WHERE customer_id > 1"
    )
    rows = shown(engine, sql)
    assert rows[1] == (
        "where",
        "big",
        ["WHERE order_id > 2"],
        [],
        ["(SELECT * FROM orders WHERE order_id > 2)"],
    )
    assert rows[4][:3] == ("where", "main", ["WHERE customer_id > 1"])
    assert rows[4][4] == []


def test_correlated_subquery_steps(engine):
    sql = (
        "SELECT name FROM customers c WHERE EXISTS "
        "(SELECT 1 FROM orders o WHERE o.customer_id = c.customer_id)"
    )
    per_row = next(r for r in shown(engine, sql) if r[0] == "per_row")
    assert per_row[2] == ["EXISTS (SELECT 1 FROM orders o WHERE o.customer_id = c.customer_id)"]
    assert per_row[3] == ["c.customer_id"]
    inner_where = next(r for r in shown(engine, sql) if r[:2] == ("where", "subquery 1 (WHERE)"))
    assert inner_where[2] == ["WHERE o.customer_id = c.customer_id"]


def test_combine_steps_mark_their_operator_and_sides(engine):
    sql = (
        "SELECT customer_id FROM customers UNION "
        "SELECT customer_id FROM orders INTERSECT ALL (SELECT order_id FROM payments) ORDER BY 1"
    )
    combines = [r for r in shown(engine, sql) if r[0] == "setop"]
    assert combines[0][2:4] == (
        ["INTERSECT ALL"],
        ["SELECT customer_id FROM orders", "(SELECT order_id FROM payments)"],
    )
    assert combines[1][2] == ["UNION"]
    assert mains(engine, sql)["order:main"] == ["ORDER BY 1"]
    assert mains(engine, sql)["select:query 3"] == ["SELECT order_id"]


def test_comments_and_odd_spacing(engine):
    sql = (
        "-- top\nSELECT  name\n  FROM   customers  /* c */\n"
        "WHERE\n   customer_id  >  1 -- more\n  AND name <> 'x'\nORDER BY name"
    )
    found = mains(engine, sql)
    assert found["where:main"] == ["WHERE\n   customer_id  >  1 -- more\n  AND name <> 'x'"]
    assert found["from:main"] == ["FROM   customers"]
    assert found["order:main"] == ["ORDER BY name"]


def test_offsets_count_characters_not_bytes(engine):
    sql = "SELECT name AS \"tên\" FROM customers WHERE name <> 'Đức'"
    assert mains(engine, sql)["where:main"] == ["WHERE name <> 'Đức'"]


def test_an_aggregate_without_group_by_owns_its_aggregates(engine):
    """A total over all rows has no GROUP BY to point at: its own part is the aggregates,
    so it gets a place in the editor (and its execution-order badge, spec 026)."""
    sql = "SELECT COUNT(*) AS n, MAX(order_id) FROM orders"
    group = next(s for s in build_steps(engine, sql) if s.kind == "group")
    assert [sql[a:b] for a, b in group.highlight["main"]] == ["COUNT(*)", "MAX(order_id)"]
