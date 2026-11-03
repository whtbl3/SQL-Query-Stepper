"""Which input columns each SELECT output reads (spec 041), from the parsed query."""

import json
from pathlib import Path

import pytest
import sqlglot

from sqlstepper.engine import Engine
from sqlstepper.lineage import column_lineage
from sqlstepper.markdown import parse_markdown_tables
from sqlstepper.steps import build_steps

SAMPLES = json.loads(
    (Path(__file__).resolve().parents[2] / "frontend" / "src" / "samples.json").read_text()
)


def lineage(sql: str, inputs: list[str]) -> list[dict]:
    select = sqlglot.parse_one(sql, read="duckdb")
    return [vars(x) for x in column_lineage(select, inputs)]


SHOP = ["product_id", "name", "category", "price"]


def test_a_plain_column_is_the_same_column():
    assert lineage("SELECT name, price FROM products", SHOP) == [
        {"reads": [1], "kind": "same", "expression": None},
        {"reads": [3], "kind": "same", "expression": None},
    ]


def test_an_alias_renames_its_column():
    assert lineage("SELECT name AS product FROM products", SHOP) == [
        {"reads": [1], "kind": "renamed", "expression": "name"},
    ]


def test_an_expression_reads_every_column_it_names():
    (total,) = lineage("SELECT price * product_id AS total FROM products", SHOP)
    assert total == {"reads": [3, 0], "kind": "computed", "expression": "price * product_id"}


def test_a_function_and_a_constant():
    upper, one = lineage("SELECT UPPER(name), 1 AS one FROM products", SHOP)
    assert upper == {"reads": [1], "kind": "computed", "expression": "UPPER(name)"}
    assert one == {"reads": [], "kind": "constant", "expression": "1"}


def test_a_column_read_twice_is_listed_once():
    (x,) = lineage("SELECT price + price AS x FROM products", SHOP)
    assert x["reads"] == [3]


def test_star_keeps_every_column_and_extras_are_computed():
    out = lineage("SELECT *, price * 2 AS double FROM products", SHOP)
    assert [o["reads"] for o in out] == [[0], [1], [2], [3], [3]]
    assert [o["kind"] for o in out] == ["same", "same", "same", "same", "computed"]


JOINED = ["c.customer_id", "c.name", "c.city", "o.order_id", "o.customer_id", "o.amount"]


def test_after_a_join_qualified_and_unqualified_names_resolve():
    out = lineage(
        "SELECT c.name, amount, o.amount * 2 AS twice FROM customers c JOIN orders o ON true",
        JOINED,
    )
    assert out[0] == {"reads": [1], "kind": "same", "expression": None}
    assert out[1] == {"reads": [5], "kind": "same", "expression": None}
    assert out[2] == {"reads": [5], "kind": "computed", "expression": "o.amount * 2"}


def test_an_ambiguous_name_draws_no_line():
    (out,) = lineage("SELECT customer_id + 0 AS x FROM customers c JOIN orders o ON true", JOINED)
    assert out == {"reads": [], "kind": "computed", "expression": "customer_id + 0"}


def test_a_qualified_star_keeps_only_its_table():
    out = lineage("SELECT o.* FROM customers c JOIN orders o ON true", JOINED)
    assert [o["reads"] for o in out] == [[3], [4], [5]]


def test_after_group_by_keys_and_aggregates_are_read_whole():
    inputs = ["department", "SUM(salary)", "COUNT(*)"]
    out = lineage(
        "SELECT department, SUM(salary) AS total, COUNT(*) FROM employees GROUP BY department",
        inputs,
    )
    assert out[0] == {"reads": [0], "kind": "same", "expression": None}
    assert out[1] == {"reads": [1], "kind": "renamed", "expression": "SUM(salary)"}
    assert out[2] == {"reads": [2], "kind": "same", "expression": None}


def test_after_a_window_its_value_is_read_whole():
    inputs = ["employee_id", "name", "salary", "RANK()"]
    out = lineage("SELECT name, RANK() OVER (ORDER BY salary DESC) AS r FROM employees", inputs)
    assert out[1] == {"reads": [3], "kind": "renamed", "expression": "RANK()"}


@pytest.fixture
def engine() -> Engine:
    e = Engine()
    for table in SAMPLES["tables"]:
        e.load_tables(parse_markdown_tables(table["markdown"], table["name"]))
    return e


def _select(steps):
    return next(s for s in steps if s.kind == "select" and s.scope is None)


def test_the_select_step_carries_its_inputs_and_lineage(engine):
    steps = build_steps(engine, "SELECT name, price * 2 AS double FROM products")
    select = _select(steps)
    assert select.detail["columns_in"] == SHOP
    assert [x["reads"] for x in select.detail["lineage"]] == [[1], [3]]
    assert select.detail["lineage"][1]["kind"] == "computed"


def test_a_cte_select_step_has_lineage_too(engine):
    steps = build_steps(
        engine, "WITH cheap AS (SELECT name FROM products WHERE price < 5) SELECT * FROM cheap"
    )
    inner = next(s for s in steps if s.kind == "select" and s.scope == "cheap")
    assert inner.detail["columns_in"] == SHOP
    assert inner.detail["lineage"] == [{"reads": [1], "kind": "same", "expression": None}]
