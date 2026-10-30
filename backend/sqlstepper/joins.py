"""Read the FROM table and each JOIN of a SELECT, and explain how a join step's rows came about.

Only the query structure is analysed here; every table is still computed by DuckDB.
"""

from collections.abc import Callable
from dataclasses import dataclass

from sqlglot import exp

from sqlstepper.errors import UnsupportedFeature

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
