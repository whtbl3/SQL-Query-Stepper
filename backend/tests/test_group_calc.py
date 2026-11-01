"""Written calculations for aggregates (spec 004). DuckDB supplies values and inputs."""

import pytest
import sqlglot

from sqlstepper.grouping import calculation
from sqlstepper.steps import build_steps


def agg(text: str):
    select = sqlglot.parse_one(f"SELECT {text} FROM t", read="duckdb")
    return select.expressions[0]


@pytest.mark.parametrize(
    ("aggregate", "value", "inputs", "rows", "expected"),
    [
        ("COUNT(*)", 2, [], 2, "COUNT(*) = 2 rows"),
        ("COUNT(*)", 1, [], 1, "COUNT(*) = 1 row"),
        ("COUNT(amount)", 1, [10.0, None], 2, "COUNT(amount) = 1 (1 NULL skipped)"),
        ("COUNT(amount)", 0, [None, None], 2, "COUNT(amount) = 0 (2 NULLs skipped)"),
        (
            "COUNT(DISTINCT amount)",
            2,
            [10.0, 5.0, 10.0],
            3,
            "COUNT(DISTINCT amount) = 2: distinct values 10, 5",
        ),
        ("SUM(amount)", 15.0, [10.0, 5.0], 2, "SUM(amount) = 10 + 5 = 15"),
        (
            "SUM(amount)",
            25.5,
            [20.5, None, 5.0],
            3,
            "SUM(amount) = 20.5 + 5 = 25.5 (1 NULL skipped)",
        ),
        ("SUM(amount)", None, [None], 1, "SUM(amount) is NULL: every value is NULL"),
        ("SUM(amount)", None, [], 0, "SUM(amount) is NULL: there are no rows"),
        ("AVG(amount)", 7.5, [10.0, 5.0], 2, "AVG(amount) = (10 + 5) / 2 = 7.5"),
        (
            "MIN(name)",
            "Alice",
            ["Bob", "Alice"],
            2,
            "MIN(name) = 'Alice': smallest of 'Bob', 'Alice'",
        ),
        (
            "MAX(amount)",
            10.0,
            [10.0, None, 5.0],
            3,
            "MAX(amount) = 10: largest of 10, 5 (1 NULL skipped)",
        ),
        (
            "SUM(amount) FILTER (WHERE id > 1)",
            5.0,
            [5.0],
            3,
            "SUM(amount) FILTER(WHERE id > 1) = 5: the only value (FILTER kept 1 of 3 rows)",
        ),
        (
            "STRING_AGG(name, ',')",
            "a,b",
            ["a", "b"],
            2,
            # sqlglot writes STRING_AGG under its other DuckDB name, LISTAGG.
            "LISTAGG(name, ',') = 'a,b' from 'a', 'b'",
        ),
    ],
)
def test_calculation(aggregate, value, inputs, rows, expected):
    assert calculation(agg(aggregate), value, inputs, rows) == expected


def test_long_inputs_are_summarized():
    inputs = [float(i) for i in range(1, 26)]
    text = calculation(agg("SUM(x)"), 325.0, inputs, 25)
    assert text == "SUM(x) = 1 + 2 + 3 + … + 25 = 325 (25 values)"


def test_calculations_reach_the_group_step(engine):
    step = next(
        s
        for s in build_steps(
            engine,
            "SELECT o.customer_id, COUNT(*), SUM(p.amount) FROM orders o "
            "LEFT JOIN payments p ON o.order_id = p.order_id GROUP BY o.customer_id",
        )
        if s.kind == "group"
    )
    assert step.detail["calculations"][0] == [
        "COUNT(*) = 3 rows",
        "SUM(p.amount) = 20.5 + 5 = 25.5 (1 NULL skipped)",
    ]


@pytest.mark.parametrize(
    ("aggregate", "inputs", "expected"),
    [
        ("SUM(amount)", [12.0], "SUM(amount) = 12: the only value"),
        ("AVG(amount)", [12.0, None], "AVG(amount) = 12: the only value (1 NULL skipped)"),
    ],
)
def test_a_single_value_is_said_plainly(aggregate, inputs, expected):
    assert calculation(agg(aggregate), 12.0, inputs, len(inputs)) == expected


def test_long_decimals_are_rounded_for_reading_and_marked():
    from sqlstepper.grouping import show_value

    assert show_value(106.66666666666667) == "≈106.67"
    assert show_value(2.25) == "2.25"
    assert show_value(180.0) == "180"
    assert show_value(0.004567) == "≈0.00457"
