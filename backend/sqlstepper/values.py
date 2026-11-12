"""VALUES lists in FROM / JOIN, including a CTE written as VALUES.

A VALUES list has no row ids, so each one is first kept as a temp table that DuckDB fills
from the list itself (row ids in written order) and the query reads that table; its name
is shown as VALUES. The temp tables are dropped afterwards.
"""

import itertools
from collections.abc import Callable
from typing import Any

from sqlglot import exp

from sqlstepper.cte import display, quote
from sqlstepper.engine import RID, Engine

from .i18n import t

_counter = itertools.count()


def _holders(select: exp.Select) -> list[exp.Expression]:
    return [h for h in [select.args.get("from_"), *(select.args.get("joins") or [])] if h]


def has_values(select: exp.Expression) -> bool:
    return isinstance(select, exp.Select) and any(
        isinstance(h.this, exp.Values) for h in _holders(select) if h is not None
    )


def build_values_steps(
    engine: Engine, select: exp.Select, build: Callable[..., list[Any]]
) -> list[Any]:
    main = select.copy()
    created: list[str] = []
    exact: list[tuple[str, str]] = []
    try:
        for holder in _holders(main):
            values = holder.this
            if not isinstance(values, exp.Values):
                continue
            internal = f"__values_{next(_counter)}"
            alias = values.alias or "_values"
            engine.con.execute(
                f'CREATE TEMP TABLE {quote(internal)} AS SELECT row_number() OVER () AS "{RID}", '
                f"* FROM {values.sql('duckdb')}"
            )
            created.append(internal)
            table = exp.Table(
                this=exp.to_identifier(internal),
                alias=exp.TableAlias(this=exp.to_identifier(alias)),
            )
            values.replace(table)
            rows = len(values.expressions)
            shown = t(f"VALUES ({rows} dòng)", f"VALUES ({rows} {'row' if rows == 1 else 'rows'})")
            # sqlglot names an unnamed list `_values`; show the list, not that name.
            exact.append(
                (table.sql("duckdb"), shown if alias == "_values" else f"{shown} AS {alias}")
            )
        steps = build(main.sql("duckdb"))
    finally:
        for internal in created:
            engine.con.execute(f"DROP TABLE IF EXISTS {quote(internal)}")
    return display(steps, [(i, "VALUES") for i in created], exact)
