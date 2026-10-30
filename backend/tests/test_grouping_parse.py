import pytest
import sqlglot

from sqlstepper.errors import UnsupportedFeature
from sqlstepper.grouping import parse_grouping

COLUMNS = {"order_id", "customer_id", "status", "amount"}


def grouping(sql: str):
    return parse_grouping(sqlglot.parse_one(sql, read="duckdb"), COLUMNS)


def keys(spec):
    return [k.sql("duckdb") for k in spec.keys]


def aggs(spec):
    return [a.sql("duckdb") for a in spec.aggregates]


def test_not_grouped_without_group_by_or_aggregates():
    assert grouping("SELECT status FROM orders") is None


def test_window_functions_are_not_grouping_aggregates():
    assert grouping("SELECT SUM(amount) OVER () FROM orders") is None


def test_plain_group_by():
    spec = grouping("SELECT customer_id, COUNT(*) FROM orders GROUP BY customer_id")
    assert keys(spec) == ["customer_id"]
    assert aggs(spec) == ["COUNT(*)"]
    assert spec.label == "GROUP BY customer_id"


def test_aggregates_from_select_and_having_without_duplicates():
    spec = grouping(
        "SELECT status, SUM(amount), COUNT(*) FROM orders GROUP BY status "
        "HAVING COUNT(*) > 1 AND MAX(amount) > 5"
    )
    assert aggs(spec) == ["SUM(amount)", "COUNT(*)", "MAX(amount)"]


def test_filter_is_part_of_the_aggregate():
    spec = grouping("SELECT SUM(amount) FILTER (WHERE order_id > 1) FROM orders")
    assert aggs(spec) == ["SUM(amount) FILTER(WHERE order_id > 1)"]


def test_position_and_alias_resolve_to_select_expressions():
    spec = grouping("SELECT customer_id * 10 AS k, status, COUNT(*) FROM orders GROUP BY k, 2")
    assert keys(spec) == ["customer_id * 10", "status"]
    assert spec.label == "GROUP BY customer_id * 10, status"


def test_real_column_wins_over_alias():
    spec = grouping("SELECT status AS customer_id, COUNT(*) FROM orders GROUP BY customer_id")
    assert keys(spec) == ["customer_id"]


def test_group_by_all_uses_every_non_aggregate_expression():
    spec = grouping("SELECT customer_id, status, COUNT(*) AS n FROM orders GROUP BY ALL")
    assert keys(spec) == ["customer_id", "status"]
    assert spec.label == "GROUP BY ALL → customer_id, status"


def test_aggregates_without_group_by_form_one_group():
    spec = grouping("SELECT COUNT(*), SUM(amount) FROM orders")
    assert spec.keys == []
    assert spec.label == "no GROUP BY: all rows form one group"


@pytest.mark.parametrize(
    ("clause", "feature"),
    [
        ("ROLLUP (status)", "ROLLUP"),
        ("CUBE (status)", "CUBE"),
        ("GROUPING SETS ((status), ())", "GROUPING SETS"),
    ],
)
def test_grouping_sets_are_unsupported(clause, feature):
    with pytest.raises(UnsupportedFeature, match=feature):
        grouping(f"SELECT status, COUNT(*) FROM orders GROUP BY {clause}")
