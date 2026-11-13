import pytest
import sqlglot

from sqlstepper.errors import UnsupportedFeature
from sqlstepper.where import check_supported, expand_aliases, split_parts


def where_of(sql: str):
    select = sqlglot.parse_one(sql, read="duckdb")
    return select, select.args["where"].this


@pytest.mark.parametrize(
    ("condition", "combinator", "parts"),
    [
        ("a = 1", None, ["a = 1"]),
        ("a = 1 AND b = 2 AND c IS NULL", "AND", ["a = 1", "b = 2", "c IS NULL"]),
        ("a = 1 OR b = 2", "OR", ["a = 1", "b = 2"]),
        ("NOT a > 1", "NOT", ["a > 1"]),
        ("a = 1 AND (b = 2 OR c = 3)", "AND", ["a = 1", "(b = 2 OR c = 3)"]),
        ("x NOT IN (1, NULL)", "NOT", ["x IN (1, NULL)"]),
    ],
)
def test_split_parts(condition, combinator, parts):
    _, where = where_of(f"SELECT * FROM t WHERE {condition}")
    got_combinator, got_parts = split_parts(where)
    assert got_combinator == combinator
    assert [p.sql("duckdb") for p in got_parts] == parts


def test_select_alias_is_expanded_with_a_note():
    select, where = where_of("SELECT x * 2 AS d, y FROM t WHERE d > 2 AND y = 1")
    expanded, notes = expand_aliases(where, select, {"x", "y"})
    assert expanded.sql("duckdb") == "(x * 2) > 2 AND y = 1"
    assert notes == ["d là x * 2 lấy từ SELECT"]


def test_real_column_wins_over_alias():
    select, where = where_of("SELECT x * 2 AS x FROM t WHERE x > 2")
    expanded, notes = expand_aliases(where, select, {"x"})
    assert expanded.sql("duckdb") == "x > 2"
    assert notes == []


def test_qualified_columns_are_never_aliases():
    select, where = where_of("SELECT o.a AS d FROM t o WHERE o.d = 1")
    expanded, notes = expand_aliases(where, select, {"a"})
    assert expanded.sql("duckdb") == "o.d = 1"
    assert notes == []


@pytest.mark.parametrize(
    "condition",
    ["x IN (SELECT 1)", "EXISTS (SELECT 1)", "x = (SELECT 1)", "a = 1 AND x IN (SELECT y FROM u)"],
)
def test_subqueries_are_unsupported(condition):
    _, where = where_of(f"SELECT * FROM t WHERE {condition}")
    with pytest.raises(UnsupportedFeature, match="subquery in WHERE"):
        check_supported(where)


def test_plain_in_list_is_supported():
    _, where = where_of("SELECT * FROM t WHERE x IN (1, 2)")
    check_supported(where)


def test_expanded_expression_keeps_its_precedence():
    select, where = where_of("SELECT a + b AS d FROM t WHERE d * 2 > 10")
    expanded, _ = expand_aliases(where, select, {"a", "b"})
    assert expanded.sql("duckdb") == "(a + b) * 2 > 10"


def test_simple_alias_needs_no_parentheses():
    select, where = where_of("SELECT upper(s) AS u FROM t WHERE u = 'A'")
    expanded, _ = expand_aliases(where, select, {"s"})
    assert expanded.sql("duckdb") == "UPPER(s) = 'A'"
