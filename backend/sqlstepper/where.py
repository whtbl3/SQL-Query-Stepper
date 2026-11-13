"""Read a WHERE condition into parts, and explain why each row was kept or removed.

DuckDB evaluates the condition and each part as extra columns (ADR 0001); this module only
decides what to evaluate and turns the results into words.
"""

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from sqlglot import exp

from sqlstepper.correlated import registered
from sqlstepper.cte import RESULTS
from sqlstepper.errors import UnsupportedFeature
from sqlstepper.grouping import show_value
from sqlstepper.joins import sql_literal

from .i18n import t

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


def own_result(node: exp.Expression, row: int | None = None) -> dict[str, Any] | None:
    """What a subquery returned: for a reference put in its place (spec 009), or for a
    correlated subquery, its answer for outer row `row` (spec 010); else None."""
    select = node.this if isinstance(node, (exp.Subquery, exp.Exists)) else node
    entry = registered(select) if isinstance(select, exp.Select) else None
    if entry is not None:
        if row is None or row >= len(entry.answers):
            return None
        answer = entry.answers[row]
        per_row = {"label": entry.label, "per_row": True}
        if entry.kind == "exists":
            return {**per_row, "kind": "rows", "count": answer}
        if entry.kind == "scalar":
            return {**per_row, "kind": "value", "value": answer}
        values = list(answer or [])
        return {**per_row, "kind": "list", "values": values, "has_null": None in values}
    if isinstance(select, exp.Select):
        source = select.args.get("from_")
        if source and isinstance(source.this, exp.Table):
            return RESULTS.get(source.this.name)
    return None


def check_supported(condition: exp.Expression, clause: str = "WHERE") -> None:
    # Subqueries were computed before the query (spec 009), or are correlated and shown
    # before this clause (spec 010); nothing else may remain.
    for node in condition.walk(prune=lambda n: isinstance(n, exp.Select)):
        if not isinstance(node, exp.Select):
            continue
        if registered(node) is None and own_result(node) is None:
            raise UnsupportedFeature(f"subquery in {clause}")


def left_operand(part: exp.Expression) -> exp.Expression | None:
    """The row's side of IN / ANY / ALL over a subquery's result, evaluated for each row."""
    inner = part.this if isinstance(part, exp.Not) else part
    if isinstance(inner, exp.In) and inner.args.get("query") is not None:
        return inner.this
    if isinstance(inner, COMPARISONS) and isinstance(inner.expression, (exp.Any, exp.All)):
        return inner.this
    return None


def _values_text(values: list[Any]) -> str:
    """Distinct values in order, up to 10."""
    shown = [show_value(v) for v in dict.fromkeys(values)]
    if len(shown) > 10:
        shown = [*shown[:9], t(f"… ({len(shown)} giá trị)", f"… ({len(shown)} values)")]
    return ", ".join(shown)


def explain_subquery(
    part: exp.Expression,
    negated: bool,
    value: bool | None,
    operands: tuple[Any, Any] | None,
    row: int | None = None,
) -> str | None:
    """Why IN / EXISTS / ANY / ALL over a subquery's result (or a comparison with a
    correlated subquery's value for this row) is what it is; None otherwise."""
    if isinstance(part, exp.Exists) and (r := own_result(part, row)):
        word = "NOT EXISTS" if negated else "EXISTS"
        n = r["count"]
        returns = "không trả về dòng nào" if n == 0 else f"trả về {n} dòng"
        rows = "no rows" if n == 0 else f"{n} row" if n == 1 else f"{n} rows"
        if r.get("per_row"):
            return t(
                f"{r['label']} {returns} với dòng này, nên {word} là {truth(value)}",
                f"{r['label']} returns {rows} for this row, so {word} is {truth(value)}",
            )
        return t(
            f"{r['label']} {returns}, nên {word} là {truth(value)} với mọi dòng",
            f"{r['label']} returns {rows}, so {word} is {truth(value)}, whatever the row",
        )
    for_row = ""
    if isinstance(part, exp.In) and (r := own_result(part.args.get("query") or part, row)):
        for_row = t(" với dòng này", " for this row") if r.get("per_row") else ""
        word = "NOT IN" if negated else "IN"
        values, label = r["values"], r["label"]
        if not values:
            return t(
                f"{label} không trả về dòng nào{for_row}, nên {word} là {truth(value)}",
                f"{label} returns no rows{for_row}, so {word} is {truth(value)}",
            )
        if operands is None:
            return None
        left, column = operands[0], part.this.sql("duckdb")
        if left is None:
            return t(
                f"{column} là NULL, nên {word} là NULL", f"{column} is NULL, so {word} is NULL"
            )
        literal = isinstance(part.this, exp.Literal)
        subject = show_value(left) if literal else f"{column} {show_value(left)}"
        listing = f"{label} ({_values_text(values)}){for_row}"
        if left in values:
            return t(
                f"{subject} có trong {listing}, nên {word} là {truth(value)}",
                f"{subject} is in {listing}, so {word} is {truth(value)}",
            )
        if r["has_null"]:
            return t(
                f"{subject} không có trong {listing}, nhưng danh sách có NULL, ",
                f"{subject} is not in {listing}, but the list contains NULL, ",
            ) + t(f"nên {word} là {truth(value)}", f"so {word} is {truth(value)}")
        return t(
            f"{subject} không có trong {listing}, nên {word} là {truth(value)}",
            f"{subject} is not in {listing}, so {word} is {truth(value)}",
        )
    if (
        isinstance(part, COMPARISONS)
        and isinstance(part.expression, (exp.Any, exp.All))
        and (r := own_result(part.expression.this, row))
    ):
        for_row = t(" với dòng này", " for this row") if r.get("per_row") else ""
        word = "ALL" if isinstance(part.expression, exp.All) else "ANY"
        values, label = r["values"], r["label"]
        if not values:
            empty = "TRUE" if word == "ALL" else "FALSE"
            return t(
                f"{label} không trả về dòng nào{for_row}, và {word} trên tập rỗng là {empty}",
                f"{label} returns no rows{for_row}, and {word} over no values is {empty}",
            )
        if operands is None:
            return None
        op = _OPERATORS[type(part)]
        listing = f"{label} ({_values_text(values)}){for_row}"
        text = t(
            f"{show_value(operands[0])} {op} {word} {listing} là {truth(value)}",
            f"{show_value(operands[0])} {op} {word} {listing} is {truth(value)}",
        )
        return f"NOT ({text})" if negated else text
    if (
        isinstance(part, COMPARISONS)
        and isinstance(part.expression, exp.Subquery)
        and (entry := registered(part.expression.this)) is not None
        and operands is not None
        and None not in operands
    ):
        op = _OPERATORS[type(part)]
        left, right = operands
        text = t(
            f"{show_value(left)} {op} {entry.label} ({show_value(right)} với dòng này) ",
            f"{show_value(left)} {op} {entry.label} ({show_value(right)} for this row) ",
        ) + t(f"là {truth(value)}", f"is {truth(value)}")
        return f"NOT ({text})" if negated else text
    return None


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
            note = t(
                f"{node.name} là {target.sql('duckdb')} lấy từ SELECT",
                f"{node.name} is {target.sql('duckdb')} from SELECT",
            )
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
        row: int | None = None,
    ) -> str:
        negated = isinstance(part, exp.Not)
        text = explain_subquery(part.this if negated else part, negated, value, operands, row)
        if text is not None:
            return text
        if _not_in_with_null(part) and value is not True:
            return t(
                "danh sách của NOT IN có NULL, nên NOT IN không bao giờ là TRUE",
                "the NOT IN list contains NULL, so NOT IN is never TRUE",
            )
        if operands is None or not isinstance(part, COMPARISONS):
            return t(
                f"{part.sql('duckdb')} là {truth(value)}", f"{part.sql('duckdb')} is {truth(value)}"
            )
        left, right = operands
        op = _OPERATORS[type(part)]
        if value is not None:
            return t(
                f"{sql_literal(left)} {op} {sql_literal(right)} là {truth(value)}",
                f"{sql_literal(left)} {op} {sql_literal(right)} is {truth(value)}",
            )
        null_side = part.this if left is None else part.expression
        text = t(f"{null_side.sql('duckdb')} là NULL", f"{null_side.sql('duckdb')} is NULL")
        if isinstance(null_side, exp.Column) and self.owner_of(null_side) in padded:
            text += t(
                " (phép nối đã điền NULL cho dòng này)", " (the join padded this row with NULL)"
            )
        text += t(
            ", nên phép so sánh là NULL, không phải TRUE", ", so the comparison is NULL, not TRUE"
        )
        if isinstance(part, exp.NEQ):
            text += t(" (NULL là chưa biết, không phải khác)", " (NULL is unknown, not different)")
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
                t("điều kiện là TRUE", "the condition is TRUE")
                if result is True
                else t(
                    "điều kiện không phải TRUE (FALSE hoặc NULL)",
                    "the condition is not TRUE (FALSE or NULL)",
                )
            )
            continue
        if values.part_values is None or values.operands is None:
            reasons.append(t(f"điều kiện là {truth(result)}", f"the condition is {truth(result)}"))
            continue
        part_values, operands = values.part_values[i], values.operands[i]

        if combinator == "NOT":
            text = explain_subquery(parts[0], True, result, operands[0], i)
            if text is not None:
                reasons.append(text)
                continue
        if combinator == "NOT" and _not_in_with_null(exp.Not(this=parts[0])) and result is not True:
            reasons.append(
                t(
                    "danh sách của NOT IN có NULL, nên NOT IN không bao giờ là TRUE",
                    "the NOT IN list contains NULL, so NOT IN is never TRUE",
                )
            )
            continue
        if combinator is None:
            reasons.append(explainer.part(parts[0], result, operands[0], padded[i], i))
            continue

        if combinator == "NOT":
            combined = t(
                f"NOT {truth(part_values[0])} là {truth(result)}",
                f"NOT {truth(part_values[0])} is {truth(result)}",
            )
        else:
            combined = f" {combinator} ".join(truth(v) for v in part_values)
            combined += t(f" là {truth(result)}", f" is {truth(result)}")
        if result is True:
            reasons.append(combined)
            continue
        k = _deciding_part(combinator, part_values, result)
        detail = explainer.part(parts[k], part_values[k], operands[k], padded[i], i)
        reasons.append(f"{combined}: {detail}")
    return reasons
