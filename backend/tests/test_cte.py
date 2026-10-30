"""CTE steps (spec 008): one step per CTE with its own steps, read like a table."""

import pytest

from sqlstepper.errors import UnsupportedFeature
from sqlstepper.steps import build_steps

CHAINED = (
    "WITH big AS (SELECT * FROM orders WHERE order_id > 2), "
    "per_customer AS (SELECT customer_id, COUNT(*) AS n FROM big GROUP BY customer_id) "
    "SELECT * FROM per_customer ORDER BY customer_id"
)


def all_text(steps) -> str:
    """Every string a user can see in the steps, nested CTE steps included."""
    import json
    from dataclasses import asdict

    return json.dumps([asdict(s) for s in steps], default=str)


def test_one_step_per_cte_before_the_main_query(engine):
    steps = build_steps(engine, CHAINED)
    assert [s.kind for s in steps] == ["cte", "cte", "from", "select", "order"]
    assert [s.label for s in steps[:3]] == ["WITH big", "WITH per_customer", "FROM per_customer"]


def test_cte_step_shows_its_table_and_its_own_steps(engine):
    big = build_steps(engine, CHAINED)[0]
    assert big.columns == ["order_id", "customer_id", "status"]
    assert [r[0] for r in big.rows] == [3, 4, 5]
    assert [s.kind for s in big.detail["steps"]] == ["from", "where", "select"]
    assert big.detail["reads"] == 1


def test_a_cte_reading_an_earlier_cte(engine):
    per_customer = build_steps(engine, CHAINED)[1]
    inner = per_customer.detail["steps"]
    assert inner[0].label == "FROM big"
    assert [r[0] for r in inner[0].rows] == [3, 4, 5]
    assert per_customer.rows == [[2, 1], [3, 1], [None, 1]]


def test_main_query_notes_its_cte_sources(engine):
    from_step = build_steps(engine, CHAINED)[2]
    assert "per_customer is the CTE from step 2" in from_step.detail["notes"]


def test_internal_names_never_show(engine):
    assert "__cte" not in all_text(build_steps(engine, CHAINED))
    joined = build_steps(
        engine,
        "WITH c AS (SELECT * FROM customers) SELECT c.name, o.order_id FROM c "
        "JOIN orders o ON c.customer_id = o.customer_id",
    )
    assert "__cte" not in all_text(joined)
    assert joined[2].label == "JOIN orders o ON c.customer_id = o.customer_id"


def test_temp_tables_are_dropped(engine):
    before = [t["name"] for t in engine.list_tables()]
    build_steps(engine, CHAINED)
    assert [t["name"] for t in engine.list_tables()] == before


def test_column_list_renames_columns(engine):
    steps = build_steps(
        engine, "WITH t(who, n) AS (SELECT name, customer_id FROM customers) SELECT who FROM t"
    )
    assert steps[0].columns == ["who", "n"]


def test_read_twice_unused_and_hiding_a_table(engine):
    steps = build_steps(
        engine,
        "WITH orders AS (SELECT * FROM customers), spare AS (SELECT 1 AS x FROM customers) "
        "SELECT a.name FROM orders a JOIN orders b ON a.customer_id = b.customer_id",
    )
    hiding, spare = steps[0], steps[1]
    assert hiding.detail["reads"] == 2
    assert any("hides the loaded table orders" in n for n in hiding.detail["notes"])
    assert spare.detail["reads"] == 0
    assert any("not used" in n for n in spare.detail["notes"])


def test_cte_row_numbers_follow_the_cte_order(engine):
    steps = build_steps(
        engine, "WITH t AS (SELECT name FROM customers ORDER BY name DESC) SELECT * FROM t"
    )
    assert [r[0] for r in steps[0].rows] == ["Dan", "Carol", "Bob", "Alice"]
    assert [r[0] for r in steps[-1].rows] == ["Dan", "Carol", "Bob", "Alice"]


@pytest.mark.parametrize(
    ("sql", "feature"),
    [
        ("WITH RECURSIVE r(n) AS (SELECT 1) SELECT * FROM r", "WITH RECURSIVE"),
        ("WITH u AS (SELECT 1 AS x UNION ALL SELECT 2) SELECT * FROM u", "set operation in a CTE"),
        ("WITH __x AS (SELECT 1 AS x) SELECT * FROM __x", "CTE names starting with __"),
    ],
)
def test_unsupported_ctes(engine, sql, feature):
    with pytest.raises(UnsupportedFeature, match=feature):
        build_steps(engine, sql)
