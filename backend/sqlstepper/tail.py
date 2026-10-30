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
    keys: list[str]  # T column for each key passed to build_tail (ORDER BY, DISTINCT ON)
    sql: str


def _resolve_key(key: exp.Expression, select: exp.Select) -> int | None:
    """The output column a sort or DISTINCT ON key names, as DuckDB reads it: a position,
    a SELECT alias (which wins over a source column), or a SELECT expression. None when
    the key is something else, to be computed from the source rows."""
    if isinstance(key, exp.Literal) and key.is_int:
        return int(key.this) - 1
    if any(isinstance(e, exp.Star) for e in select.expressions):
        return None
    if isinstance(key, exp.Column) and not key.table:
        for i, e in enumerate(select.expressions):
            if isinstance(e, exp.Alias) and e.alias.lower() == key.name.lower():
                return i
    text = key.sql("duckdb")
    for i, e in enumerate(select.expressions):
        if (e.this if isinstance(e, exp.Alias) else e).sql("duckdb") == text:
            return i
    return None


def build_tail(
    describe: Describe,
    select: exp.Select,
    row_ids: list[exp.Expression],
    group_keys: list[exp.Expression] | None,
    keys: list[exp.Expression] | None = None,
) -> TailRows:
    """`row_ids` identify source rows in a plain query; `group_keys` identify groups in a
    grouped one (None when the query does not group). `keys` (ORDER BY, DISTINCT ON) are
    resolved to output columns, or computed as hidden columns."""
    keys = keys or []
    resolved = [_resolve_key(k, select) for k in keys]
    s0 = select.copy()
    for arg in ("distinct", "order", "limit", "offset"):
        s0.set(arg, None)
    if group_keys is not None:
        hidden = [k.copy().as_(f"__gk_{i}") for i, k in enumerate(group_keys)]
    elif any(isinstance(e, exp.Star) for e in select.expressions):
        hidden = []  # `*` already brings every source's row id
    else:
        hidden = [r.copy().as_(f"__rid_{i}") for i, r in enumerate(row_ids)]
    hidden += [k.copy().as_(f"__ord_{i}") for i, k in enumerate(keys) if resolved[i] is None]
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
        elif column.startswith("__ord_"):
            renamed.append(column)
        else:
            renamed.append(f"__out_{len(outputs)}")
            outputs.append(renamed[-1])
            names.append(column)

    order = ", ".join(f"{i} NULLS LAST" for i in ids)
    numbered = f"ROW_NUMBER() OVER ({'ORDER BY ' + order if order else ''}) AS __pos"
    aliases = ", ".join(_quote(n) for n in renamed)
    sql = f"SELECT *, {numbered} FROM ({s0_sql}) AS __s({aliases})"
    key_refs = [outputs[r] if r is not None else f"__ord_{i}" for i, r in enumerate(resolved)]
    return TailRows(names, outputs, ids, key_refs, sql)


def ordered_sql(refs: list[str], ordering: list[exp.Ordered]) -> list[str]:
    """`ref DESC NULLS LAST` for each sort key, as the user wrote the direction."""
    return [
        f"{ref} {'DESC' if o.args.get('desc') else 'ASC'} "
        f"NULLS {'FIRST' if o.args.get('nulls_first') else 'LAST'}"
        for ref, o in zip(refs, ordering, strict=True)
    ]


def distinct_window(tail: TailRows, on_refs: list[str] | None, order_by: list[str]) -> str:
    """Window that ranks equal rows: DISTINCT compares every output column (NULLs equal, as
    PARTITION BY does); DISTINCT ON compares its keys and ranks by ORDER BY first."""
    partition = ", ".join(on_refs or tail.outputs)
    order = ", ".join([*(order_by if on_refs else []), "__pos"])
    return f"(PARTITION BY {partition} ORDER BY {order})"


def distinct_rows(
    run: Run, tail: TailRows, on_refs: list[str] | None, order_by: list[str]
) -> tuple[list[int], list[int]]:
    """Per SELECT row (in `__pos` order): its rank among equal rows and the position of
    the row that is kept."""
    window = distinct_window(tail, on_refs, order_by)
    _, rows = run(
        f"SELECT ROW_NUMBER() OVER {window} AS __rank, FIRST_VALUE(__pos) OVER {window} "
        f"AS __first FROM ({tail.sql}) AS __t ORDER BY __pos"
    )
    return [r[0] for r in rows], [r[1] for r in rows]


@dataclass
class OrderedRows:
    values: list[list[Any]]  # output columns, in the new order
    extra: list[list[Any]]  # per sort key that is not an output column, its values
    positions: list[int]  # each row's position before sorting
    tie_counts: list[int]  # rows sharing all sort key values with this one
    tie_groups: list[int]  # equal sort keys → equal number


def order_rows(
    run: Run, tail: TailRows, key_refs: list[str], order_by: list[str], distinct: str | None
) -> OrderedRows:
    """Rows (kept by DISTINCT, when `distinct` is its window) sorted by DuckDB."""
    base = (
        f"SELECT *, ROW_NUMBER() OVER {distinct} AS __rank FROM ({tail.sql}) AS __t"
        if distinct
        else tail.sql
    )
    extra_refs = [r for r in key_refs if r.startswith("__ord_")]
    picked = [
        *tail.outputs,
        *extra_refs,
        "__pos",
        f"COUNT(*) OVER (PARTITION BY {', '.join(key_refs)}) AS __tie_n",
        f"DENSE_RANK() OVER (ORDER BY {', '.join(order_by)}) AS __tie_g",
        f"ROW_NUMBER() OVER (ORDER BY {', '.join([*order_by, '__pos'])}) AS __new",
    ]
    where = "WHERE __rank = 1" if distinct else ""
    _, rows = run(f"SELECT {', '.join(picked)} FROM ({base}) AS __b {where} ORDER BY __new")
    n, e = len(tail.outputs), len(extra_refs)
    return OrderedRows(
        values=[list(r[:n]) for r in rows],
        extra=[[r[n + k] for r in rows] for k in range(e)],
        positions=[r[n + e] for r in rows],
        tie_counts=[r[n + e + 1] for r in rows],
        tie_groups=[r[n + e + 2] for r in rows],
    )


def expressions_shown(select: exp.Select) -> list[str | None] | None:
    """`alias ← expression` per output column, None for plain columns; None for `*`."""
    if any(isinstance(e, exp.Star) for e in select.expressions):
        return None
    shown: list[str | None] = []
    for e in select.expressions:
        if isinstance(e, exp.Alias):
            # A window function was computed by its WINDOW step, where its column is named by
            # the function alone; show it the same way here so the two steps line up.
            inner = e.this.transform(lambda n: n.this.copy() if isinstance(n, exp.Window) else n)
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
