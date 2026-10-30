import pytest
import sqlglot

from sqlstepper.errors import UnsupportedFeature
from sqlstepper.joins import KeyPair, parse_sources

SCHEMAS = {
    "customers": ["customer_id", "name"],
    "orders": ["order_id", "customer_id", "status"],
    "payments": ["order_id", "amount"],
}


def parse(sql: str):
    return parse_sources(sqlglot.parse_one(sql, read="duckdb"), SCHEMAS.__getitem__)


def test_from_only_has_no_joins():
    first, joins = parse("SELECT * FROM customers")
    assert (first.alias, first.table, first.columns) == (
        "customers",
        "customers",
        SCHEMAS["customers"],
    )
    assert joins == []


@pytest.mark.parametrize(
    ("join", "label", "keeps_left", "keeps_right"),
    [
        ("JOIN", "JOIN", False, False),
        ("INNER JOIN", "JOIN", False, False),
        ("LEFT JOIN", "LEFT JOIN", True, False),
        ("LEFT OUTER JOIN", "LEFT JOIN", True, False),
        ("RIGHT JOIN", "RIGHT JOIN", False, True),
        ("FULL OUTER JOIN", "FULL JOIN", True, True),
    ],
)
def test_join_types(join, label, keeps_left, keeps_right):
    _, (j,) = parse(f"SELECT * FROM customers c {join} orders o ON c.customer_id = o.customer_id")
    assert (j.join_type, j.keeps_left, j.keeps_right) == (label, keeps_left, keeps_right)
    assert j.source.alias == "o"
    assert j.label == f"{label} orders o ON c.customer_id = o.customer_id"
    assert j.keys == [KeyPair("c", "customer_id", "o", "customer_id")]


@pytest.mark.parametrize(
    "sql", ["SELECT * FROM customers CROSS JOIN orders", "SELECT * FROM customers, orders"]
)
def test_cross_joins(sql):
    _, (j,) = parse(sql)
    assert j.join_type == "CROSS JOIN"
    assert j.keys == []
    assert j.label == "CROSS JOIN orders"


def test_using_resolves_the_left_table():
    _, (j,) = parse("SELECT * FROM customers JOIN orders USING (customer_id)")
    assert j.keys == [KeyPair("customers", "customer_id", "orders", "customer_id")]
    assert j.label == "JOIN orders USING (customer_id)"


def test_unqualified_and_reversed_columns_are_resolved():
    _, (j,) = parse("SELECT * FROM customers JOIN orders ON orders.customer_id = customer_id")
    # customer_id is in both tables, so the unqualified one is ambiguous: no specific keys.
    assert j.keys is None
    _, (j,) = parse("SELECT * FROM orders o JOIN payments p ON p.order_id = o.order_id")
    assert j.keys == [KeyPair("o", "order_id", "p", "order_id")]


def test_composite_equality_keys():
    _, (j,) = parse(
        "SELECT * FROM orders o JOIN payments p "
        "ON o.order_id = p.order_id AND o.order_id = p.amount"
    )
    assert j.keys == [
        KeyPair("o", "order_id", "p", "order_id"),
        KeyPair("o", "order_id", "p", "amount"),
    ]


@pytest.mark.parametrize(
    "on",
    [
        "c.customer_id > o.customer_id",
        "c.customer_id = o.customer_id OR o.status = 'x'",
        "c.customer_id = o.customer_id + 1",
        "o.status = 'Completed'",
    ],
)
def test_other_conditions_have_no_specific_keys(on):
    _, (j,) = parse(f"SELECT * FROM customers c JOIN orders o ON {on}")
    assert j.keys is None


def test_three_table_chain_in_order():
    first, joins = parse(
        "SELECT * FROM customers c JOIN orders o ON c.customer_id = o.customer_id "
        "LEFT JOIN payments p ON o.order_id = p.order_id"
    )
    assert [first.alias] + [j.source.alias for j in joins] == ["c", "o", "p"]
    assert joins[1].keys == [KeyPair("o", "order_id", "p", "order_id")]


@pytest.mark.parametrize(
    ("sql", "feature"),
    [
        ("SELECT * FROM customers NATURAL JOIN orders", "NATURAL JOIN"),
        (
            "SELECT * FROM customers c ASOF JOIN orders o ON c.customer_id >= o.customer_id",
            "ASOF JOIN",
        ),
        ("SELECT * FROM customers POSITIONAL JOIN orders", "POSITIONAL JOIN"),
        (
            "SELECT * FROM customers c SEMI JOIN orders o ON c.customer_id = o.customer_id",
            "SEMI JOIN",
        ),
        (
            "SELECT * FROM customers c ANTI JOIN orders o ON c.customer_id = o.customer_id",
            "ANTI JOIN",
        ),
        ("SELECT * FROM customers c JOIN (SELECT 1 AS x) s ON true", "subquery in JOIN"),
        ("SELECT * FROM (SELECT 1 AS x) s", "subquery in FROM"),
        ("SELECT * FROM read_csv('/etc/passwd') JOIN orders ON true", "table function in FROM"),
    ],
)
def test_unsupported_forms_are_named(sql, feature):
    with pytest.raises(UnsupportedFeature, match=feature):
        parse(sql)
