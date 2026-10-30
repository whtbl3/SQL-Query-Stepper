"""CTE steps (spec 008): each CTE's own steps, in one pipeline, then read like a table."""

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


def test_cte_steps_come_first_in_one_pipeline(engine):
    steps = build_steps(engine, CHAINED)
    assert [s.kind for s in steps] == [
        *["from", "where", "select"],
        *["from", "group", "select"],
        *["from", "select", "order"],
    ]
    assert [s.scope for s in steps] == [*["big"] * 3, *["per_customer"] * 3, *[None] * 3]
    assert [s.label for s in steps[::3]] == ["FROM orders", "FROM big", "FROM per_customer"]


def test_a_ctes_steps_show_what_happens_inside_it(engine):
    steps = build_steps(engine, CHAINED)
    where = steps[1]
    assert where.row_status.count("removed") == 2
    group = steps[4]
    assert group.detail["members"]


def test_last_step_of_a_cte_is_its_table(engine):
    last = build_steps(engine, CHAINED)[2]
    kept = [r[0] for r, st in zip(last.rows, last.row_status, strict=True) if st != "removed"]
    assert kept == [3, 4, 5]
    assert last.detail["cte_result"] == {
        "name": "big",
        "kind": "cte",
        "columns": ["order_id", "customer_id", "status"],
        "rows": 3,
        "reads": 1,
        "read_by": ["per_customer"],
        "notes": [],
    }


def test_a_cte_reading_an_earlier_cte(engine):
    from_big = build_steps(engine, CHAINED)[3]
    assert from_big.label == "FROM big"
    assert from_big.detail["cte_source"] == "big"
    assert [r[0] for r in from_big.rows] == [3, 4, 5]


def test_main_query_notes_its_cte_sources(engine):
    from_step = build_steps(engine, CHAINED)[6]
    assert from_step.detail["cte_source"] == "per_customer"
    assert (
        "per_customer is a CTE (the result of WITH per_customer), not a loaded table"
        in (from_step.detail["notes"])
    )
    assert from_step.rows == [[2, 1], [3, 1], [None, 1]]


def test_internal_names_never_show(engine):
    assert "__cte" not in all_text(build_steps(engine, CHAINED))
    joined = build_steps(
        engine,
        "WITH c AS (SELECT * FROM customers) SELECT c.name, o.order_id FROM c "
        "JOIN orders o ON c.customer_id = o.customer_id",
    )
    assert "__cte" not in all_text(joined)
    assert "JOIN orders o ON c.customer_id = o.customer_id" in [s.label for s in joined]


def test_temp_tables_are_dropped(engine):
    before = [t["name"] for t in engine.list_tables()]
    build_steps(engine, CHAINED)
    assert [t["name"] for t in engine.list_tables()] == before


def test_column_list_renames_columns(engine):
    steps = build_steps(
        engine, "WITH t(who, n) AS (SELECT name, customer_id FROM customers) SELECT who FROM t"
    )
    last = [s for s in steps if s.scope == "t"][-1]
    assert last.detail["cte_result"]["columns"] == ["who", "n"]
    assert [s for s in steps if s.scope is None][0].columns == ["who", "n"]


def test_read_twice_unused_and_hiding_a_table(engine):
    steps = build_steps(
        engine,
        "WITH orders AS (SELECT * FROM customers), spare AS (SELECT 1 AS x FROM customers) "
        "SELECT a.name FROM orders a JOIN orders b ON a.customer_id = b.customer_id",
    )
    hiding = [s for s in steps if s.scope == "orders"][-1].detail["cte_result"]
    spare = [s for s in steps if s.scope == "spare"][-1].detail["cte_result"]
    assert hiding["reads"] == 2
    assert hiding["read_by"] == [None]
    assert any("hides the loaded table orders" in n for n in hiding["notes"])
    assert spare["reads"] == 0
    assert any("not used" in n for n in spare["notes"])


def test_cte_row_numbers_follow_the_cte_order(engine):
    steps = build_steps(
        engine, "WITH t AS (SELECT name FROM customers ORDER BY name DESC) SELECT * FROM t"
    )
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
