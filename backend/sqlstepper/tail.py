"""The last steps of a query: SELECT, DISTINCT, ORDER BY and LIMIT / OFFSET (spec 006).

Every table is computed by DuckDB (ADR 0001). The user's SELECT, without DISTINCT, ORDER
BY, LIMIT and OFFSET, runs as `S0` with hidden columns that identify where each row came
from. `T` wraps it, renames every column by position (`__out_0`, `__id_0`, …) so `*` and
repeated names are safe, and numbers the rows (`__pos`). Later steps are window queries
over `T`.
"""

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from sqlglot import exp

from sqlstepper.engine import is_rid

Run = Callable[[str], tuple[list[str], list[tuple[Any, ...]]]]
Describe = Callable[[str], list[str]]  # column names of a query, without running it fully


def _quote(name: str) -> str:
    return '"' + name.replace('"', '""') + '"'


@dataclass
class TailRows:
    """`T`: output column names as shown, and the SQL of the numbered rows."""

    names: list[str]
    outputs: list[str]  # positional names in T, one per output column
    ids: list[str]  # identity columns in T (row ids, or group keys)
    sql: str


def build_tail(
    describe: Describe,
    select: exp.Select,
    row_ids: list[exp.Expression],
    group_keys: list[exp.Expression] | None,
) -> TailRows:
    """`row_ids` identify source rows in a plain query; `group_keys` identify groups in a
    grouped one (None when the query does not group)."""
    s0 = select.copy()
    for arg in ("distinct", "order", "limit", "offset"):
        s0.set(arg, None)
    if group_keys is not None:
        hidden = [k.copy().as_(f"__gk_{i}") for i, k in enumerate(group_keys)]
    elif any(isinstance(e, exp.Star) for e in select.expressions):
        hidden = []  # `*` already brings every source's row id
    else:
        hidden = [r.copy().as_(f"__rid_{i}") for i, r in enumerate(row_ids)]
    if hidden:
        s0 = s0.select(*hidden, append=True)
    s0_sql = s0.sql("duckdb")

    # Names straight from S0: a wrapping subquery would rename repeated names (customer_id_1).
    columns = describe(s0_sql)
    names: list[str] = []
    outputs: list[str] = []
    ids: list[str] = []
    renamed: list[str] = []
    for column in columns:
        if is_rid(column) or column.startswith("__gk_"):
            renamed.append(f"__id_{len(ids)}")
            ids.append(renamed[-1])
        else:
            renamed.append(f"__out_{len(outputs)}")
            outputs.append(renamed[-1])
            names.append(column)

    order = ", ".join(f"{i} NULLS LAST" for i in ids)
    numbered = f"ROW_NUMBER() OVER ({'ORDER BY ' + order if order else ''}) AS __pos"
    aliases = ", ".join(_quote(n) for n in renamed)
    sql = f"SELECT *, {numbered} FROM ({s0_sql}) AS __s({aliases})"
    return TailRows(names, outputs, ids, sql)


def expressions_shown(select: exp.Select) -> list[str | None] | None:
    """`alias ← expression` per output column, None for plain columns; None for `*`."""
    if any(isinstance(e, exp.Star) for e in select.expressions):
        return None
    shown: list[str | None] = []
    for e in select.expressions:
        if isinstance(e, exp.Alias):
            inner = e.this
            same = isinstance(inner, exp.Column) and inner.name == e.alias
            shown.append(None if same else f"{e.alias} ← {inner.sql('duckdb')}")
        else:
            shown.append(None)
    return shown


def select_rows(
    run: Run, tail: TailRows
) -> tuple[list[list[Any]], list[tuple[Any, ...]], list[int]]:
    """Rows of the SELECT step in `__pos` order: output values, identities, positions."""
    picked = ", ".join([*tail.outputs, *tail.ids, "__pos"])
    _, rows = run(f"SELECT {picked} FROM ({tail.sql}) AS __t ORDER BY __pos")
    n_out, n_id = len(tail.outputs), len(tail.ids)
    values = [list(r[:n_out]) for r in rows]
    identities = [tuple(r[n_out : n_out + n_id]) for r in rows]
    positions = [r[-1] for r in rows]
    return values, identities, positions


def previous_rows(
    identities: list[tuple[Any, ...]],
    previous_sources: list[list[Any]],
    previous_rows_values: list[list[Any]],
    key_count: int | None,
) -> list[int | None]:
    """Row number in the previous step for each identity: by row ids, or by group keys."""
    if key_count is None:
        index = {tuple(src): i for i, src in enumerate(previous_sources)}
    else:
        index = {tuple(row[:key_count]): i for i, row in enumerate(previous_rows_values)}
    return [index[i] + 1 if i in index else None for i in identities]
