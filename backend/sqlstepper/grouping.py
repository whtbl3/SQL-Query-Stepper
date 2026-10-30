"""Read GROUP BY / aggregates from a SELECT, and explain each group's aggregate values.

DuckDB forms the groups, lists each group's member rows and computes every aggregate
(ADR 0001); this module only decides what to ask for and puts the answers into words.
"""

from dataclasses import dataclass

from sqlglot import exp

from sqlstepper.errors import UnsupportedFeature

_GROUPING_SETS = {exp.Rollup: "ROLLUP", exp.Cube: "CUBE", exp.GroupingSets: "GROUPING SETS"}


@dataclass
class GroupingSpec:
    keys: list[exp.Expression]
    aggregates: list[exp.Expression]
    label: str


def _aggregates_in(node: exp.Expression) -> list[exp.Expression]:
    """Grouping aggregates in an expression; `agg FILTER (...)` counts as one aggregate,
    and aggregates used as window functions (`SUM(x) OVER ()`) do not count."""
    found: list[exp.Expression] = []
    for agg in node.find_all(exp.AggFunc):
        if isinstance(agg.parent, exp.Window):
            continue
        found.append(agg.parent if isinstance(agg.parent, exp.Filter) else agg)
    return found


def _unalias(e: exp.Expression) -> exp.Expression:
    return e.this if isinstance(e, exp.Alias) else e


def _resolve_key(
    key: exp.Expression, select: exp.Select, source_columns: set[str]
) -> exp.Expression:
    """A GROUP BY item as DuckDB reads it: a position or a SELECT alias means that expression."""
    if isinstance(key, exp.Literal) and key.is_int:
        return _unalias(select.expressions[int(key.this) - 1]).copy()
    if isinstance(key, exp.Column) and not key.table and key.name.lower() not in source_columns:
        for e in select.expressions:
            if isinstance(e, exp.Alias) and e.alias.lower() == key.name.lower():
                return e.this.copy()
    return key.copy()


def parse_grouping(select: exp.Select, source_columns: set[str]) -> GroupingSpec | None:
    """None when the query does not group (no GROUP BY and no aggregate)."""
    having = select.args.get("having")
    aggregates: list[exp.Expression] = []
    seen: set[str] = set()
    for node in [*select.expressions, *([having.this] if having else [])]:
        for agg in _aggregates_in(node):
            text = agg.sql("duckdb")
            if text not in seen:
                seen.add(text)
                aggregates.append(agg)

    group = select.args.get("group")
    if group is None:
        if not aggregates:
            return None
        return GroupingSpec([], aggregates, "no GROUP BY: all rows form one group")

    for item in group.expressions:
        for node_type, name in _GROUPING_SETS.items():
            if isinstance(item, node_type):
                raise UnsupportedFeature(name)

    if group.args.get("all"):
        keys = [
            _unalias(e).copy()
            for e in select.expressions
            if not isinstance(e, exp.Star) and not _aggregates_in(e)
        ]
        label = "GROUP BY ALL → " + ", ".join(k.sql("duckdb") for k in keys)
    else:
        keys = [_resolve_key(k, select, source_columns) for k in group.expressions]
        label = "GROUP BY " + ", ".join(k.sql("duckdb") for k in keys)
    return GroupingSpec(keys, aggregates, label)
