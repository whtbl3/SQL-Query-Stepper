"""Non-correlated subqueries (spec 009): their steps first, then used by the main query."""

import json
from dataclasses import asdict

import pytest

from sqlstepper.errors import StepError, UnsupportedFeature
from sqlstepper.steps import build_steps


def scopes(steps) -> list[str | None]:
    """Each group's scope once, in pipeline order."""
    seen: list[str | None] = []
    for s in steps:
        if not seen or seen[-1] != s.scope:
            seen.append(s.scope)
    return seen


def result_of(steps, scope):
    return [s for s in steps if s.scope == scope][-1].detail["cte_result"]


def step(steps, kind):
    return next(s for s in steps if s.scope is None and s.kind == kind)


def test_derived_table_is_read_like_a_cte(engine):
    steps = build_steps(
        engine,
        "SELECT t.customer_id FROM (SELECT customer_id, COUNT(*) AS n FROM orders "
        "GROUP BY customer_id) AS t WHERE t.n > 1",
    )
    assert scopes(steps) == ["t", None]
    assert result_of(steps, "t")["kind"] == "from"
    from_t = step(steps, "from")
    assert from_t.label == "FROM t"
    assert from_t.detail["cte_source"] == "t"


def test_derived_table_without_alias(engine):
    steps = build_steps(engine, "SELECT * FROM (SELECT name FROM customers)")
    assert scopes(steps) == ["unnamed_subquery", None]


def test_scalar_subquery_in_where(engine):
    steps = build_steps(
        engine, "SELECT * FROM payments WHERE amount > (SELECT AVG(amount) FROM payments)"
    )
    assert scopes(steps) == ["subquery 1 (WHERE)", None]
    assert result_of(steps, "subquery 1 (WHERE)")["returns"] == {"kind": "value", "value": 10.125}
    where = step(steps, "where")
    assert where.label == "WHERE amount > (subquery 1)"
    assert where.reasons[0] == "20.5 > 10.125 là TRUE"
    assert "__cte" not in json.dumps([asdict(s) for s in steps], default=str)


def test_scalar_subquery_in_select_is_noted(engine):
    steps = build_steps(
        engine, "SELECT amount - (SELECT MIN(amount) FROM payments) AS m FROM payments"
    )
    assert scopes(steps) == ["subquery 1 (SELECT)", None]
    assert "subquery 1 = 3" in step(steps, "select").detail["notes"]


def test_unaliased_scalar_subquery_keeps_duckdbs_column_name(engine):
    steps = build_steps(engine, "SELECT order_id, (SELECT MAX(amount) FROM payments) FROM payments")
    assert scopes(steps) == ["subquery 1 (SELECT)", None]
    assert steps[-1].columns == ["order_id", "(SELECT max(amount) FROM payments)"]
    assert [s.kind for s in steps if s.scope is None] == ["from", "select"]


def test_in_subquery_reasons(engine):
    steps = build_steps(
        engine,
        "SELECT name FROM customers WHERE customer_id IN "
        "(SELECT customer_id FROM orders WHERE status = 'Completed')",
    )
    assert result_of(steps, "subquery 1 (WHERE)")["returns"] == {
        "kind": "list",
        "values": [1, 3, None],
        "has_null": True,
    }
    reasons = step(steps, "where").reasons
    assert reasons[0] == "customer_id 1 có trong subquery 1 (1, 3, NULL), nên IN là TRUE"
    assert reasons[1] == (
        "customer_id 2 không có trong subquery 1 (1, 3, NULL), nhưng danh sách có NULL, "
        "nên IN là NULL"
    )


def test_not_in_with_null_keeps_nothing(engine):
    steps = build_steps(
        engine,
        "SELECT name FROM customers WHERE customer_id NOT IN (SELECT customer_id FROM orders)",
    )
    where = step(steps, "where")
    assert "removed" in where.row_status and "kept" not in where.row_status
    assert where.reasons[3] == (
        "customer_id 4 không có trong subquery 1 (1, 2, 3, NULL), nhưng danh sách có NULL, "
        "nên NOT IN là NULL"
    )
    assert (
        where.reasons[0] == "customer_id 1 có trong subquery 1 (1, 2, 3, NULL), nên NOT IN là FALSE"
    )


def test_exists_is_the_same_for_every_row(engine):
    steps = build_steps(
        engine,
        "SELECT name FROM customers WHERE EXISTS (SELECT 1 FROM payments WHERE amount > 100)",
    )
    assert result_of(steps, "subquery 1 (WHERE)")["returns"] == {"kind": "rows", "count": 0}
    assert set(step(steps, "where").reasons) == {
        "subquery 1 không trả về dòng nào, nên EXISTS là FALSE với mọi dòng"
    }


def test_all_and_any(engine):
    steps = build_steps(
        engine,
        "SELECT * FROM payments WHERE amount >= ALL (SELECT amount FROM payments "
        "WHERE order_id = 1)",
    )
    reasons = step(steps, "where").reasons
    assert reasons[0] == "20.5 >= ALL subquery 1 (20.5, 5) là TRUE"
    assert reasons[2] == "12 >= ALL subquery 1 (20.5, 5) là FALSE"
    empty = build_steps(
        engine,
        "SELECT * FROM payments WHERE amount > ALL (SELECT amount FROM payments "
        "WHERE order_id = 99)",
    )
    assert step(empty, "where").reasons[0] == (
        "subquery 1 không trả về dòng nào, và ALL trên tập rỗng là TRUE"
    )


def test_nested_subqueries_get_their_own_groups(engine):
    steps = build_steps(
        engine,
        "SELECT name FROM customers WHERE customer_id IN (SELECT customer_id FROM orders "
        "WHERE order_id IN (SELECT order_id FROM payments))",
    )
    assert scopes(steps) == ["subquery 2 (WHERE)", "subquery 1 (WHERE)", None]


def test_subquery_inside_a_cte(engine):
    steps = build_steps(
        engine,
        "WITH c AS (SELECT * FROM customers WHERE customer_id IN "
        "(SELECT customer_id FROM orders)) SELECT name FROM c",
    )
    assert scopes(steps) == ["subquery 1 (WHERE)", "c", None]


def test_temp_tables_are_dropped(engine):
    before = engine.list_tables()
    build_steps(engine, "SELECT * FROM payments WHERE amount > (SELECT AVG(amount) FROM payments)")
    assert engine.list_tables() == before


def test_scalar_subquery_with_many_rows(engine):
    with pytest.raises(StepError, match="subquery 1 trả về 4 dòng, nhưng"):
        build_steps(engine, "SELECT * FROM payments WHERE amount > (SELECT amount FROM payments)")


def test_correlated_subquery_in_from_is_not_supported(engine):
    with pytest.raises(UnsupportedFeature, match="correlated subquery in FROM"):
        build_steps(
            engine,
            "SELECT * FROM customers c, "
            "(SELECT * FROM orders o WHERE o.customer_id = c.customer_id) t",
        )


@pytest.mark.parametrize(
    "sql",
    [
        "SELECT * FROM payments ORDER BY (SELECT MAX(amount) FROM payments)",
        "SELECT * FROM customers c JOIN orders o ON o.customer_id IN "
        "(SELECT customer_id FROM orders)",
    ],
)
def test_subqueries_elsewhere_are_not_supported(engine, sql):
    with pytest.raises(UnsupportedFeature, match="subquery in"):
        build_steps(engine, sql)


def test_where_in_subquery_gives_values_for_a_diagram(engine):
    steps = build_steps(
        engine,
        "SELECT name FROM customers WHERE customer_id NOT IN (SELECT customer_id FROM orders)",
    )
    where = next(s for s in steps if s.kind == "where" and s.scope is None)
    d = where.detail["in_subquery"]
    assert d["negated"] is True
    assert d["subquery"] == "subquery 1"
    assert d["has_null"] is True
    assert d["left"] == [1, 2, 3, 4]
    assert sorted(v for v in d["values"] if v is not None) == [1, 1, 2, 3]
