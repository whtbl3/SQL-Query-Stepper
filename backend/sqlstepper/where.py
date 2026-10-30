"""Read a WHERE condition into parts, and explain why each row was kept or removed.

DuckDB evaluates the condition and each part as extra columns (ADR 0001); this module only
decides what to evaluate and turns the results into words.
"""

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from sqlglot import exp

from sqlstepper.errors import UnsupportedFeature
from sqlstepper.joins import sql_literal

_OPERATORS: dict[type[exp.Expression], str] = {
    exp.EQ: "=",
    exp.NEQ: "<>",
    exp.GT: ">",
    exp.GTE: ">=",
    exp.LT: "<",
    exp.LTE: "<=",
}
COMPARISONS = tuple(_OPERATORS)

_ATOMIC = (exp.Column, exp.Literal, exp.Func, exp.Null, exp.Boolean, exp.Paren)


def check_supported(condition: exp.Expression, clause: str = "WHERE") -> None:
    if condition.find(exp.Subquery, exp.Exists, exp.Select):
        raise UnsupportedFeature(f"subquery in {clause}")


def split_parts(condition: exp.Expression) -> tuple[str | None, list[exp.Expression]]:
    """Top-level structure: ("AND" | "OR" | "NOT" | None, parts)."""
    if isinstance(condition, (exp.And, exp.Or)):
        combinator = "AND" if isinstance(condition, exp.And) else "OR"
        # flatten() drops the parentheses of a nested AND/OR; keep them so it reads as one part.
        parts = [
            exp.Paren(this=p) if isinstance(p, exp.Connector) else p for p in condition.flatten()
        ]
        return combinator, parts
    if isinstance(condition, exp.Not):
        return "NOT", [condition.this]
    return None, [condition]


def expand_aliases(
    condition: exp.Expression, select: exp.Select, source_columns: set[str]
) -> tuple[exp.Expression, list[str]]:
    """Replace SELECT aliases used in WHERE by their expressions, as DuckDB resolves them.

    A real column of a source always wins over an alias of the same name.
    """
    aliases = {
        e.alias.lower(): e.this
        for e in select.expressions
        if isinstance(e, exp.Alias) and e.alias.lower() not in source_columns
    }
    notes: list[str] = []

    def replace(node: exp.Expression) -> exp.Expression:
        if isinstance(node, exp.Column) and not node.table and node.name.lower() in aliases:
            target = aliases[node.name.lower()]
            note = f"{node.name} is {target.sql('duckdb')} from SELECT"
            if note not in notes:
                notes.append(note)
            copy = target.copy()
            return copy if isinstance(copy, _ATOMIC) else exp.Paren(this=copy)
        return node

    return condition.copy().transform(replace), notes


@dataclass
class WhereValues:
    """What DuckDB computed for the WHERE condition, per row."""

    results: list[bool | None]
    # Per row, per part: the part's result; None when parts could not be evaluated alone.
    part_values: list[list[bool | None]] | None
    # Per row, per part: (left, right) operand values for comparisons, else None.
    operands: list[list[tuple[Any, Any] | None]] | None


def truth(value: bool | None) -> str:
    return "NULL" if value is None else "TRUE" if value else "FALSE"


def _not_in_with_null(part: exp.Expression) -> bool:
    """`x NOT IN (..., NULL)` written as NOT (x IN (...)) with a NULL literal in the list."""
    inner = part.this if isinstance(part, exp.Not) else None
    return isinstance(inner, exp.In) and any(isinstance(e, exp.Null) for e in inner.expressions)


class WhereExplainer:
    def __init__(self, owner_of: Callable[[exp.Column], str | None]) -> None:
        self.owner_of = owner_of

    def part(
        self,
        part: exp.Expression,
        value: bool | None,
        operands: tuple[Any, Any] | None,
        padded: set[str],
    ) -> str:
        if _not_in_with_null(part) and value is not True:
            return "the NOT IN list contains NULL, so NOT IN is never TRUE"
        if operands is None or not isinstance(part, COMPARISONS):
            return f"{part.sql('duckdb')} is {truth(value)}"
        left, right = operands
        op = _OPERATORS[type(part)]
        if value is not None:
            return f"{sql_literal(left)} {op} {sql_literal(right)} is {truth(value)}"
        null_side = part.this if left is None else part.expression
        text = f"{null_side.sql('duckdb')} is NULL"
        if isinstance(null_side, exp.Column) and self.owner_of(null_side) in padded:
            text += " (the join padded this row with NULL)"
        text += ", so the comparison is NULL, not TRUE"
        if isinstance(part, exp.NEQ):
            text += " (NULL is unknown, not different)"
        return text


def _deciding_part(combinator: str, values: list[bool | None], result: bool | None) -> int:
    """Which part made the row's result what it is."""
    if combinator == "AND":
        for wanted in (False, None):
            if wanted in values:
                return values.index(wanted)
    if combinator == "OR" and result is None and None in values:
        return values.index(None)
    return 0


def explain_where(
    combinator: str | None,
    parts: list[exp.Expression],
    values: WhereValues,
    exact: bool,
    padded: list[set[str]],
    owner_of: Callable[[exp.Column], str | None],
) -> list[str]:
    """One sentence per row: why WHERE kept or removed it."""
    explainer = WhereExplainer(owner_of)
    reasons: list[str] = []
    for i, result in enumerate(values.results):
        if not exact:
            reasons.append(
                "the condition is TRUE"
                if result is True
                else "the condition is not TRUE (FALSE or NULL)"
            )
            continue
        if values.part_values is None or values.operands is None:
            reasons.append(f"the condition is {truth(result)}")
            continue
        part_values, operands = values.part_values[i], values.operands[i]

        if combinator == "NOT" and _not_in_with_null(exp.Not(this=parts[0])) and result is not True:
            reasons.append("the NOT IN list contains NULL, so NOT IN is never TRUE")
            continue
        if combinator is None:
            reasons.append(explainer.part(parts[0], result, operands[0], padded[i]))
            continue

        if combinator == "NOT":
            combined = f"NOT {truth(part_values[0])} is {truth(result)}"
        else:
            combined = f" {combinator} ".join(truth(v) for v in part_values)
            combined += f" is {truth(result)}"
        if result is True:
            reasons.append(combined)
            continue
        k = _deciding_part(combinator, part_values, result)
        detail = explainer.part(parts[k], part_values[k], operands[k], padded[i])
        reasons.append(f"{combined}: {detail}")
    return reasons
