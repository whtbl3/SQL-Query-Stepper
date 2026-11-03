"""Which input columns each SELECT output reads (spec 041), read from the parsed query.

Nothing here touches rows: the step's values are DuckDB's (ADR 0001). This only says, for
the picture of the SELECT step, which columns of the step before each output comes from.
A name that cannot be resolved for certain gets no line, never a guessed one.
"""

from dataclasses import dataclass, field
from typing import Literal

from sqlglot import exp


@dataclass
class Lineage:
    reads: list[int] = field(default_factory=list)
    kind: Literal["same", "renamed", "computed", "constant"] = "same"
    # The expression as written (alias removed); None for a column kept as it is.
    expression: str | None = None


def _bare(name: str) -> str:
    """An input name without its source alias: `c.name` -> `name`."""
    return name.rsplit(".", 1)[-1] if "." in name and not name.endswith(")") else name


def _shown(node: exp.Expression) -> str:
    """The expression as the steps before name it: a window function by the function alone."""
    plain = node.transform(lambda n: n.this.copy() if isinstance(n, exp.Window) else n)
    return plain.sql("duckdb")


def _resolve(column: exp.Column, inputs: list[str]) -> int | None:
    lowered = [i.lower() for i in inputs]
    name = column.name.lower()
    table = column.table.lower()
    if table:
        wanted = f"{table}.{name}"
        return lowered.index(wanted) if wanted in lowered else None
    if name in lowered:
        return lowered.index(name)
    ends = [i for i, n in enumerate(lowered) if n.endswith(f".{name}")]
    return ends[0] if len(ends) == 1 else None


def _star(star: exp.Expression, inputs: list[str]) -> list[Lineage]:
    table = star.table.lower() if isinstance(star, exp.Column) else ""
    return [
        Lineage([i], "same")
        for i, name in enumerate(inputs)
        if not table or name.lower().startswith(f"{table}.")
    ]


def _one(expression: exp.Expression, inputs: list[str]) -> Lineage:
    alias = expression.alias if isinstance(expression, exp.Alias) else ""
    inner = expression.this if isinstance(expression, exp.Alias) else expression
    text = _shown(inner)
    lowered = [i.lower() for i in inputs]

    # The whole expression is a column of the step before: a key, an aggregate, a window
    # value, or a column itself.
    whole = None
    if isinstance(inner, exp.Column):
        whole = _resolve(inner, inputs)
    elif text.lower() in lowered:
        whole = lowered.index(text.lower())
    if whole is not None:
        renamed = bool(alias) and alias.lower() != _bare(inputs[whole]).lower()
        return Lineage([whole], "renamed" if renamed else "same", text if renamed else None)

    reads: list[int] = []
    for column in inner.find_all(exp.Column):
        found = _resolve(column, inputs)
        if found is not None and found not in reads:
            reads.append(found)
    has_columns = any(True for _ in inner.find_all(exp.Column))
    return Lineage(reads, "computed" if has_columns or reads else "constant", text)


def column_lineage(select: exp.Select, inputs: list[str]) -> list[Lineage]:
    """One entry per output column of `select`, given the columns of the step before."""
    out: list[Lineage] = []
    for expression in select.expressions:
        if isinstance(expression, exp.Star) or (
            isinstance(expression, exp.Column) and isinstance(expression.this, exp.Star)
        ):
            out.extend(_star(expression, inputs))
        else:
            out.append(_one(expression, inputs))
    return out
