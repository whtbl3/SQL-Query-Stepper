"""Read the FROM table and each JOIN of a SELECT, and explain how a join step's rows came about.

Only the query structure is analysed here; every table is still computed by DuckDB.
"""

import datetime
from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from sqlglot import exp

from sqlstepper.errors import UnsupportedFeature

from .i18n import t

ColumnsOf = Callable[[str], list[str]]


@dataclass
class Source:
    """One table in FROM or JOIN, as the query names it."""

    alias: str
    table: str
    columns: list[str]

    def display(self) -> str:
        return self.table if self.alias == self.table else f"{self.table} {self.alias}"


@dataclass(frozen=True)
class KeyPair:
    """`left_alias.left_column = right_alias.right_column` in an equi-join."""

    left_alias: str
    left_column: str
    right_alias: str
    right_column: str


@dataclass
class JoinSpec:
    source: Source
    join_type: str  # "JOIN", "LEFT JOIN", "RIGHT JOIN", "FULL JOIN", "CROSS JOIN"
    keeps_left: bool  # unmatched rows from the tables so far are kept (padded)
    keeps_right: bool  # unmatched rows from the new table are kept (padded)
    label: str
    # [] for CROSS; the equality pairs for a simple equi-join; None for any other condition.
    keys: list[KeyPair] | None


def _source(node: exp.Expression, where: str, columns_of: ColumnsOf) -> Source:
    if isinstance(node, exp.Lateral):
        raise UnsupportedFeature("LATERAL")
    if not isinstance(node, exp.Table):
        raise UnsupportedFeature(f"subquery in {where}")
    if not isinstance(node.this, exp.Identifier):
        raise UnsupportedFeature(f"table function in {where}")
    return Source(node.alias_or_name, node.name, columns_of(node.name))


def _owner(column: exp.Column, sources: list[Source]) -> Source | None:
    """The source a column reference belongs to, or None if unknown or ambiguous."""
    if column.table:
        matches = [s for s in sources if s.alias.lower() == column.table.lower()]
    else:
        name = column.name.lower()
        matches = [s for s in sources if name in (c.lower() for c in s.columns)]
    return matches[0] if len(matches) == 1 else None


def _equi_keys(
    condition: exp.Expression, left: list[Source], right: Source
) -> list[KeyPair] | None:
    """Pairs for `l.a = r.b [AND ...]`, or None if the condition is anything else."""
    parts = list(condition.flatten()) if isinstance(condition, exp.And) else [condition]
    everyone = [*left, right]
    keys: list[KeyPair] = []
    for part in parts:
        if not isinstance(part, exp.EQ):
            return None
        a, b = part.this, part.expression
        if not (isinstance(a, exp.Column) and isinstance(b, exp.Column)):
            return None
        owner_a, owner_b = _owner(a, everyone), _owner(b, everyone)
        if owner_a is None or owner_b is None:
            return None
        if owner_b is right and owner_a is not right:
            keys.append(KeyPair(owner_a.alias, a.name, right.alias, b.name))
        elif owner_a is right and owner_b is not right:
            keys.append(KeyPair(owner_b.alias, b.name, right.alias, a.name))
        else:
            return None
    return keys


def _join_spec(join: exp.Join, left: list[Source], columns_of: ColumnsOf) -> JoinSpec:
    method, kind, side = join.method.upper(), join.kind.upper(), join.side.upper()
    if method:
        raise UnsupportedFeature(f"{method} JOIN")
    if kind in ("SEMI", "ANTI"):
        raise UnsupportedFeature(f"{kind} JOIN")
    right = _source(join.this, "JOIN", columns_of)
    on = join.args.get("on")
    using = [u.name for u in join.args.get("using") or []]

    if kind == "CROSS" or (not side and on is None and not using):
        return JoinSpec(right, "CROSS JOIN", False, False, f"CROSS JOIN {right.display()}", [])

    join_type = f"{side} JOIN" if side else "JOIN"
    if using:
        keys: list[KeyPair] | None = []
        for name in using:
            owner = next((s for s in left if name.lower() in (c.lower() for c in s.columns)), None)
            if owner is None or keys is None:
                keys = None
                continue
            keys.append(KeyPair(owner.alias, name, right.alias, name))
        condition_text = f"USING ({', '.join(using)})"
    else:
        keys = _equi_keys(on, left, right) if on is not None else None
        condition_text = f"ON {on.sql('duckdb')}" if on is not None else ""
    label = f"{join_type} {right.display()} {condition_text}".strip()
    return JoinSpec(
        right, join_type, side in ("LEFT", "FULL"), side in ("RIGHT", "FULL"), label, keys
    )


def parse_sources(select: exp.Select, columns_of: ColumnsOf) -> tuple[Source, list[JoinSpec]]:
    """The FROM source and one JoinSpec per JOIN, in written order."""
    first = _source(select.args["from_"].this, "FROM", columns_of)
    sources = [first]
    joins: list[JoinSpec] = []
    for join in select.args.get("joins") or []:
        spec = _join_spec(join, sources, columns_of)
        joins.append(spec)
        sources.append(spec.source)
    return first, joins


# ---------- Explaining a join step ----------


@dataclass
class StepTable:
    """A step's visible rows (qualified `alias.column` names) and per-row source row ids."""

    columns: list[str]
    rows: list[list[Any]]
    rids: list[list[int | None]]

    def as_dicts(self) -> list[dict[str, Any]]:
        return [dict(zip(self.columns, row, strict=True)) for row in self.rows]


def sql_literal(value: Any) -> str:
    """A value the way it would be written in SQL: 'Bob', 4, NULL, TRUE."""
    if value is None:
        return "NULL"
    if isinstance(value, bool):
        return "TRUE" if value else "FALSE"
    if isinstance(value, str):
        return "'" + value.replace("'", "''") + "'"
    if isinstance(value, datetime.datetime):
        return f"'{value.isoformat(sep=' ')}'"
    if isinstance(value, datetime.date):
        return f"'{value.isoformat()}'"
    return str(value)


def row_label(names: list[str], rids: list[int | None]) -> str:
    """`c #1 + o #2`: the source rows a combined row came from."""
    return " + ".join(f"{n} #{r}" for n, r in zip(names, rids, strict=True) if r is not None)


class JoinExplainer:
    def __init__(self, spec: JoinSpec, left_sources: list[Source]) -> None:
        self.spec = spec
        self.left = left_sources
        self.tables = {s.alias: s.table for s in left_sources}

    def _left_name(self, k: KeyPair) -> str:
        return f"{k.left_alias}.{k.left_column}"

    def _right_name(self, k: KeyPair) -> str:
        return f"{k.right_alias}.{k.right_column}"

    def _left_table(self) -> str | None:
        """The one table the left rows come from, or None for the rows joined so far."""
        owners = {k.left_alias for k in self.spec.keys or []}
        if self.spec.keys and len(owners) == 1:
            return self.tables[owners.pop()]
        return self.left[0].table if len(self.left) == 1 else None

    def _left_tables_text(self) -> str:
        table = self._left_table()
        return t(f"dòng của {table}", f"{table} row") if table else t("dòng đến giờ", "row so far")

    def matched(self, row: dict[str, Any]) -> str:
        keys = self.spec.keys
        if keys == []:
            return t("mọi cặp dòng", "every pair of rows")
        if keys is None:
            return t("điều kiện ON là TRUE", "the ON condition was true")
        return " AND ".join(
            f"{self._left_name(k)} = {self._right_name(k)} "
            f"({sql_literal(row[self._left_name(k)])} = {sql_literal(row[self._right_name(k)])})"
            for k in keys
        )

    def left_without_match(self, row: dict[str, Any]) -> str:
        keys, table = self.spec.keys, self.spec.source.table
        if not keys:
            return t(
                f"điều kiện ON là FALSE hoặc NULL với mọi dòng của {table}",
                f"the ON condition was false or NULL for every {table} row",
            )
        nulls = [self._left_name(k) for k in keys if row[self._left_name(k)] is None]
        if nulls:
            return t(f"không thể khớp: {nulls[0]} là NULL", f"cannot match: {nulls[0]} is NULL")
        return self._no_row(
            table, [k.right_column for k in keys], [row[self._left_name(k)] for k in keys]
        )

    def right_without_match(self, row: dict[str, Any]) -> str:
        keys = self.spec.keys
        if not keys:
            return t(
                f"điều kiện ON là FALSE hoặc NULL với mọi {self._left_tables_text()}",
                f"the ON condition was false or NULL for every {self._left_tables_text()}",
            )
        nulls = [self._right_name(k) for k in keys if row[self._right_name(k)] is None]
        if nulls:
            return t(f"không thể khớp: {nulls[0]} là NULL", f"cannot match: {nulls[0]} is NULL")
        return self._no_row(
            self._left_table() or t("các dòng đến giờ", "the rows so far"),
            [k.left_column for k in keys],
            [row[self._right_name(k)] for k in keys],
        )

    @staticmethod
    def _no_row(table: str, columns: list[str], values: list[Any]) -> str:
        if len(columns) == 1:
            return t(
                f"không có dòng nào của {table} có {columns[0]} = {sql_literal(values[0])}",
                f"no {table} row has {columns[0]} = {sql_literal(values[0])}",
            )
        cols = ", ".join(columns)
        vals = ", ".join(sql_literal(v) for v in values)
        return t(
            f"không có dòng nào của {table} có ({cols}) = ({vals})",
            f"no {table} row has ({cols}) = ({vals})",
        )


def explain_join(
    spec: JoinSpec,
    left_sources: list[Source],
    before: StepTable,
    after: StepTable,
    right: StepTable,
    statuses: list[str],
) -> tuple[list[str | None], list[dict[str, Any]]]:
    """Per-row reasons for a join step, and the rows that found no partner and were dropped."""
    explainer = JoinExplainer(spec, left_sources)
    left_names = [s.alias for s in left_sources]
    right_name = spec.source.alias

    matched_rows = [r for r, s in zip(after.rids, statuses, strict=True) if s == "matched"]
    left_counts = Counter(tuple(r[:-1]) for r in matched_rows)
    right_counts = Counter(r[-1] for r in matched_rows)
    left_seen: Counter[tuple[int | None, ...]] = Counter()
    right_seen: Counter[int | None] = Counter()

    reasons: list[str | None] = []
    for row, rids, status in zip(after.as_dicts(), after.rids, statuses, strict=True):
        left_key, right_key = tuple(rids[:-1]), rids[-1]
        if status != "matched":
            padded_right = right_key is None
            reasons.append(
                explainer.left_without_match(row)
                if padded_right
                else explainer.right_without_match(row)
            )
            continue
        text = explainer.matched(row)
        if spec.keys != []:  # every row repeats in a CROSS JOIN; saying so adds nothing
            left_seen[left_key] += 1
            right_seen[right_key] += 1
            if left_counts[left_key] > 1:
                text += (
                    t(
                        f"; khớp thứ {left_seen[left_key]}/{left_counts[left_key]} của ",
                        f"; {left_seen[left_key]} of {left_counts[left_key]} matches for ",
                    )
                    + f"{row_label(left_names, list(left_key))}"
                )
            if right_counts[right_key] > 1:
                text += (
                    t(
                        f"; khớp thứ {right_seen[right_key]}/{right_counts[right_key]} của ",
                        f"; {right_seen[right_key]} of {right_counts[right_key]} matches for ",
                    )
                    + f"{right_name} #{right_key}"
                )
        reasons.append(text)

    unmatched: list[dict[str, Any]] = []
    if spec.keys != []:
        if not spec.keeps_left:
            kept = {tuple(r[:-1]) for r in after.rids}
            for row, values, rids in zip(before.as_dicts(), before.rows, before.rids, strict=True):
                if tuple(rids) not in kept:
                    unmatched.append(
                        {
                            "side": "left",
                            "sources": [
                                {"name": n, "row": r}
                                for n, r in zip(left_names, rids, strict=True)
                                if r is not None
                            ],
                            "columns": before.columns,
                            "values": values,
                            "reason": explainer.left_without_match(row),
                        }
                    )
        if not spec.keeps_right:
            kept_right = {r[-1] for r in after.rids}
            for row, values, rids in zip(right.as_dicts(), right.rows, right.rids, strict=True):
                if rids[0] not in kept_right:
                    unmatched.append(
                        {
                            "side": "right",
                            "sources": [{"name": right_name, "row": rids[0]}],
                            "columns": right.columns,
                            "values": values,
                            "reason": explainer.right_without_match(row),
                        }
                    )
    return reasons, unmatched


# ---------- Colouring a join step ----------


def match_groups(
    before_rids: list[list[int | None]],
    right_rids: list[int | None],
    after_rids: list[list[int | None]],
    statuses: list[str],
) -> dict[str, Any]:
    """Which rows of a join step share a colour: rows linked by the pairs DuckDB produced.

    Returns a colour group (or None when unmatched) per row of the step's left input, right
    input and result, plus whether colouring is useful (not when every row pairs with every
    row, as in a CROSS JOIN).
    """
    parent: dict[tuple[Any, ...], tuple[Any, ...]] = {}

    def find(node: tuple[Any, ...]) -> tuple[Any, ...]:
        parent.setdefault(node, node)
        while parent[node] != node:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    def union(a: tuple[Any, ...], b: tuple[Any, ...]) -> None:
        parent[find(a)] = find(b)

    pairs = [
        (("L", tuple(r[:-1])), ("R", r[-1]))
        for r, s in zip(after_rids, statuses, strict=True)
        if s == "matched"
    ]
    for left, right in pairs:
        union(left, right)
    linked = {node for pair in pairs for node in pair}

    numbers: dict[tuple[Any, ...], int] = {}

    def group(node: tuple[Any, ...]) -> int | None:
        if node not in linked:
            return None
        return numbers.setdefault(find(node), len(numbers))

    left = [group(("L", tuple(r))) for r in before_rids]
    right = [group(("R", r)) for r in right_rids]
    result = [
        group(("L", tuple(r[:-1]))) if s == "matched" else None
        for r, s in zip(after_rids, statuses, strict=True)
    ]
    every_pair = len(pairs) > 0 and len(pairs) == len(before_rids) * len(right_rids)
    return {"left": left, "right": right, "result": result, "colorable": not every_pair}
