"""Read GROUP BY / aggregates from a SELECT, and explain each group's aggregate values.

DuckDB forms the groups, lists each group's member rows and computes every aggregate
(ADR 0001); this module only decides what to ask for and puts the answers into words.
"""

import math
from dataclasses import dataclass, field
from typing import Any

from sqlglot import exp

from sqlstepper.astutil import find_outside_subqueries
from sqlstepper.errors import UnsupportedFeature
from sqlstepper.joins import sql_literal

from .i18n import t

# Where an aggregate is used: {"kind": "column" | "clause", "name": "deliveries" | "HAVING"}.
Use = dict[str, str]

_GROUPING_SETS = {exp.Rollup: "ROLLUP", exp.Cube: "CUBE", exp.GroupingSets: "GROUPING SETS"}


@dataclass
class GroupingSpec:
    keys: list[exp.Expression]
    aggregates: list[exp.Expression]
    label: str
    # Per aggregate: where the query uses it (SELECT alias or expression, or "HAVING").
    uses: list[list[Use]] = field(default_factory=list)


def _aggregates_in(node: exp.Expression) -> list[exp.Expression]:
    """Grouping aggregates in an expression; `agg FILTER (...)` counts as one aggregate,
    and aggregates used as window functions (`SUM(x) OVER ()`) do not count."""
    found: list[exp.Expression] = []
    for agg in find_outside_subqueries(node, exp.AggFunc):
        if isinstance(agg.parent, exp.Window):
            continue
        found.append(agg.parent if isinstance(agg.parent, exp.Filter) else agg)
    return found


def _aggregate_uses(select: exp.Select, aggregates: list[exp.Expression]) -> list[list[Use]]:
    """For each aggregate, the SELECT output columns (by alias) and clauses that use it.

    The kind is kept apart from the name so an alias like `deliveries` cannot be mistaken
    for a table of the same name.
    """
    having = select.args.get("having")
    uses: list[list[Use]] = []
    for agg in aggregates:
        text = agg.sql("duckdb")
        found: list[Use] = [
            {"kind": "column", "name": e.alias if isinstance(e, exp.Alias) else e.sql("duckdb")}
            for e in select.expressions
            if any(a.sql("duckdb") == text for a in _aggregates_in(e))
        ]
        if having is not None and any(a.sql("duckdb") == text for a in _aggregates_in(having.this)):
            found.append({"kind": "clause", "name": "HAVING"})
        uses.append(found)
    return uses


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

    uses = _aggregate_uses(select, aggregates)
    group = select.args.get("group")
    if group is None:
        if not aggregates:
            return None
        # No GROUP BY: the step only works out its aggregates over all the rows (one group).
        label = "AGGREGATE " + ", ".join(a.sql("duckdb") for a in aggregates)
        return GroupingSpec([], aggregates, label, uses)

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
    return GroupingSpec(keys, aggregates, label, uses)


def aggregate_argument(agg: exp.Expression) -> exp.Expression | None:
    """The value an aggregate reads per row (`amount` in SUM(DISTINCT amount)); None for
    COUNT(*)."""
    inner = agg.this if isinstance(agg, exp.Filter) else agg
    arg = inner.this
    if arg is None or isinstance(arg, exp.Star):
        return None
    if isinstance(arg, exp.Distinct):
        return arg.expressions[0]
    return arg


def show_value(value: Any) -> str:
    """A value as SQL would write it, for reading: whole doubles without `.0`, others to
    two decimals (three significant digits when smaller), marked ≈ when that rounded them.
    Only for display; the steps compare the full values."""
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    if isinstance(value, float) and math.isfinite(value):
        short = f"{value:.2f}" if abs(value) >= 0.01 else f"{value:.3g}"
        short = short.rstrip("0").rstrip(".") if "." in short and "e" not in short else short
        return short if float(short) == value else f"≈{short}"
    return sql_literal(value)


def _listing(values: list[Any], separator: str) -> str:
    """Up to 10 values in full; longer lists keep the first three and the last."""
    shown = [show_value(v) for v in values]
    if len(shown) > 10:
        shown = [*shown[:3], "…", shown[-1]]
    return separator.join(shown)


def _count_note(values: list[Any], what: str) -> str:
    n = len(values)
    if n <= 10:
        return ""
    return t(
        f" ({n} {_WORDS.get(what, what)})", f" ({n} {what if what.endswith('s') else what + 's'})"
    )


_WORDS = {"row": "dòng", "values": "giá trị"}


def _plural(n: int, word: str) -> str:
    """3 rows → 3 dòng: Vietnamese has no plural; English adds its s."""
    return t(f"{n} {_WORDS.get(word, word)}", f"{n} {word}{'' if n == 1 else 's'}")


def calculation(agg: exp.Expression, value: Any, inputs: list[Any], rows: int) -> str:
    """How DuckDB arrived at an aggregate's value for one group, in words.

    `inputs` are the values DuckDB passed to the aggregate (after FILTER), in row order;
    `rows` is the group's size. Nothing is recomputed here.
    """
    name = agg.sql("duckdb")
    inner = agg.this if isinstance(agg, exp.Filter) else agg
    distinct = isinstance(inner.this, exp.Distinct)
    present = [v for v in inputs if v is not None]
    if distinct:
        present = list(dict.fromkeys(present))
    nulls = sum(v is None for v in inputs)
    skipped = (
        t(f" (bỏ qua {_plural(nulls, 'NULL')})", f" ({_plural(nulls, 'NULL')} skipped)")
        if nulls
        else ""
    )
    kept = (
        t(
            f" (FILTER giữ {len(inputs)} trong {rows} dòng)",
            f" (FILTER kept {len(inputs)} of {rows} rows)",
        )
        if isinstance(agg, exp.Filter)
        else ""
    )

    if isinstance(inner, exp.Count):
        if aggregate_argument(agg) is None:
            return f"{name} = {_plural(value, 'row')}{kept}"
        if distinct:
            return t(
                f"{name} = {value}: các giá trị khác nhau {_listing(present, ', ')}{kept}",
                f"{name} = {value}: distinct values {_listing(present, ', ')}{kept}",
            )
        return f"{name} = {value}{skipped}{kept}"

    if value is None and isinstance(inner, (exp.Sum, exp.Avg, exp.Min, exp.Max)):
        why = (
            t("mọi giá trị đều là NULL", "every value is NULL")
            if inputs
            else t("không có dòng nào", "there are no rows")
        )
        return t(f"{name} là NULL: {why}{kept}", f"{name} is NULL: {why}{kept}")

    if isinstance(inner, (exp.Sum, exp.Avg)) and len(present) == 1:
        return t(
            f"{name} = {show_value(value)}: giá trị duy nhất{skipped}{kept}",
            f"{name} = {show_value(value)}: the only value{skipped}{kept}",
        )
    if isinstance(inner, exp.Sum):
        return (
            f"{name} = {_listing(present, ' + ')} = {show_value(value)}"
            f"{_count_note(present, 'values')}{skipped}{kept}"
        )
    if isinstance(inner, exp.Avg):
        return (
            f"{name} = ({_listing(present, ' + ')}) / {len(present)} = {show_value(value)}"
            f"{skipped}{kept}"
        )
    if isinstance(inner, (exp.Min, exp.Max)):
        least = isinstance(inner, exp.Min)
        listed = _listing(present, ", ")
        return t(
            f"{name} = {show_value(value)}: {'nhỏ nhất' if least else 'lớn nhất'} trong {listed}"
            f"{skipped}{kept}",
            f"{name} = {show_value(value)}: the {'smallest' if least else 'largest'} of {listed}"
            f"{skipped}{kept}",
        )
    listed = _listing(inputs, ", ")
    return t(
        f"{name} = {show_value(value)} từ {listed}{kept}",
        f"{name} = {show_value(value)} from {listed}{kept}",
    )


def group_notes(grouping: GroupingSpec, rows: list[list[Any]], empty: bool) -> list[str]:
    notes: list[str] = []
    if not grouping.keys:
        notes.append(
            t(
                "không có GROUP BY: mọi dòng gộp thành một nhóm",
                "no GROUP BY: all rows form one group",
            )
        )
        if empty:
            notes.append(
                t(
                    "không có dòng nào tới bước này; không "
                    "có GROUP BY thì hàm tổng hợp vẫn trả về ",
                    "no rows reached this step; without GROUP BY an aggregate still returns ",
                )
                + t("một dòng (COUNT là 0, SUM là NULL)", "one row (COUNT is 0, SUM is NULL)")
            )
        return notes
    if not rows:
        notes.append(
            t("không có dòng nào, nên không có nhóm nào", "no rows, so there are no groups")
        )
    elif any(v is None for row in rows for v in row[: len(grouping.keys)]):
        notes.append(t("các khóa NULL được gộp chung một nhóm", "NULL keys are grouped together"))
    return notes


def columns_read(expression: exp.Expression | None, member_columns: list[str]) -> list[str]:
    """The member columns an expression reads, in order, each once.

    `o.customer_id` names a member column exactly; an unqualified `amount` names `amount` or,
    after a join, the only `<alias>.amount`.
    """
    if expression is None:
        return []
    lowered = {c.lower(): c for c in member_columns}
    found: list[str] = []
    for column in find_outside_subqueries(expression, exp.Column):
        name = column.name.lower()
        if column.table:
            match = lowered.get(f"{column.table.lower()}.{name}")
        else:
            candidates = [
                c for low, c in lowered.items() if low == name or low.endswith(f".{name}")
            ]
            match = candidates[0] if len(candidates) == 1 else None
        if match and match not in found:
            found.append(match)
    return found
