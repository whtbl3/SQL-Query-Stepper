"""Read a WHERE condition into parts, and explain why each row was kept or removed.

DuckDB evaluates the condition and each part as extra columns (ADR 0001); this module only
decides what to evaluate and turns the results into words.
"""

from sqlglot import exp

from sqlstepper.errors import UnsupportedFeature

_ATOMIC = (exp.Column, exp.Literal, exp.Func, exp.Null, exp.Boolean, exp.Paren)


def check_supported(condition: exp.Expression) -> None:
    if condition.find(exp.Subquery, exp.Exists, exp.Select):
        raise UnsupportedFeature("subquery in WHERE")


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
