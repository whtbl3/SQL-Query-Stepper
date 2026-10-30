"""CTEs (spec 008): each CTE becomes a step with its own steps, then a table the rest reads.

Every CTE's table is the result of its own steps, which DuckDB computed (ADR 0001). It is
kept as a temp table `__cte_<n>_<name>` for the rest of the query and dropped afterwards;
references to it are rewritten on the AST, and internal names are rewritten back to the
CTE's name in everything shown.
"""

import itertools
import re
from collections.abc import Callable
from dataclasses import fields, is_dataclass
from typing import Any

from sqlglot import exp

from sqlstepper.engine import RID, Engine, is_hidden, row_ids, strip_rid
from sqlstepper.errors import UnsupportedFeature

_counter = itertools.count()


def _quote(name: str) -> str:
    return '"' + name.replace('"', '""') + '"'


def _rewrite(node: exp.Expression, ctes: dict[str, tuple[str, str]], reads: dict[str, int]):
    """Point table references named like a CTE at its temp table, keeping the CTE's name as
    alias; count reads per CTE."""

    def replace(n: exp.Expression) -> exp.Expression:
        if isinstance(n, exp.Table) and not n.args.get("db") and n.name.lower() in ctes:
            internal, name = ctes[n.name.lower()]
            reads[n.name.lower()] = reads.get(n.name.lower(), 0) + 1
            table = n.copy()
            table.set("this", exp.to_identifier(internal))
            if not table.alias:
                table.set("alias", exp.TableAlias(this=exp.to_identifier(name)))
            return table
        return n

    return node.transform(replace)


def _display(value: Any, names: list[tuple[str, str]]) -> Any:
    """Rewrite internal temp-table names to CTE names in every string of a step tree."""
    if isinstance(value, str):
        for internal, name in names:
            value = re.sub(
                rf'"?{re.escape(internal)}"?(?:\s+AS)?\s+{re.escape(name)}\b', name, value
            )
            value = re.sub(rf'"?{re.escape(internal)}"?', name, value)
        return value
    if isinstance(value, list):
        return [_display(v, names) for v in value]
    if isinstance(value, dict):
        return {k: _display(v, names) for k, v in value.items()}
    if is_dataclass(value) and not isinstance(value, type):
        for f in fields(value):
            setattr(value, f.name, _display(getattr(value, f.name), names))
        return value
    return value


def build_cte_steps(
    engine: Engine,
    select: exp.Select,
    build: Callable[[str], list[Any]],
    make_step: Callable[..., Any],
) -> list[Any]:
    """One step per CTE, in written order, then the main query's steps."""
    with_ = select.args["with_"]
    if with_.args.get("recursive"):
        raise UnsupportedFeature("WITH RECURSIVE")
    loaded = {n.lower() for n in engine.table_names()}
    ctes: dict[str, tuple[str, str]] = {}
    reads: dict[str, int] = {}
    created: list[str] = []
    steps: list[Any] = []
    try:
        for cte in with_.expressions:
            name = cte.alias
            if name.startswith("__"):
                raise UnsupportedFeature("CTE names starting with __")
            if not isinstance(cte.this, exp.Select):
                raise UnsupportedFeature("set operation in a CTE")
            body = _rewrite(cte.this.copy(), ctes, reads)
            body_sql = body.sql("duckdb")
            own_steps = build(body_sql)

            # The CTE's table: its last step's kept rows, in that step's order, with the types
            # DuckDB gives the body (and the column list, when there is one).
            column_list = [c.name for c in cte.args["alias"].columns or []]
            renamed = f"AS __s({', '.join(map(_quote, column_list))})" if column_list else ""
            # A body like `SELECT * FROM orders` also brings our hidden row ids; the CTE's own
            # last step leaves them out, and so does its table.
            described = [
                d
                for d in engine.con.execute(
                    f"DESCRIBE SELECT * FROM ({body_sql}) {renamed}"
                ).fetchall()
                if not is_hidden(d[0])
            ]
            last = own_steps[-1]
            values = [
                row for row, st in zip(last.rows, last.row_status, strict=True) if st != "removed"
            ]
            internal = f"__cte_{next(_counter)}_{name}"
            definition = ", ".join(
                [f'"{RID}" BIGINT', *(f"{_quote(c)} {t}" for c, t, *_ in described)]
            )
            engine.con.execute(f"CREATE TEMP TABLE {_quote(internal)} ({definition})")
            created.append(internal)
            if values:
                placeholders = ", ".join("?" * (len(described) + 1))
                engine.con.executemany(
                    f"INSERT INTO {_quote(internal)} VALUES ({placeholders})",
                    [[i + 1, *row] for i, row in enumerate(values)],
                )
            ctes[name.lower()] = (internal, name)
            columns, rows = engine.run(f"SELECT * FROM {_quote(internal)} ORDER BY {RID}")
            table = strip_rid(columns, rows)
            notes = []
            if name.lower() in loaded:
                notes.append(f"this CTE hides the loaded table {name} for this query")
            steps.append(
                make_step(
                    "cte",
                    f"WITH {name}",
                    "",
                    table["columns"],
                    table["rows"],
                    ["added"] * len(rows),
                    [None] * len(rows),
                    [],
                    row_ids(columns, rows),
                    {"name": name, "steps": own_steps, "notes": notes},
                )
            )

        main = select.copy()
        main.set("with_", None)
        main = _rewrite(main, ctes, reads)
        main_steps = build(main.sql("duckdb"))
    finally:
        for internal in created:
            engine.con.execute(f"DROP TABLE IF EXISTS {_quote(internal)}")

    for step in steps:
        key = step.detail["name"].lower()
        step.detail["reads"] = reads.get(key, 0)
        if step.detail["reads"] == 0:
            step.detail["notes"].append("not used: nothing in the query reads this CTE")

    # FROM / JOIN steps of the main query whose source is a CTE say so.
    sources = [select.args["from_"].this, *(j.this for j in select.args.get("joins") or [])]
    position = {name.lower(): i + 1 for i, name in enumerate(s.detail["name"] for s in steps)}
    reading = [s for s in main_steps if s.kind in ("from", "join")]
    for step, source in zip(reading, sources, strict=False):
        if isinstance(source, exp.Table) and source.name.lower() in position:
            note = f"{source.name} is the CTE from step {position[source.name.lower()]}"
            step.detail = {
                **(step.detail or {}),
                "notes": [*((step.detail or {}).get("notes") or []), note],
            }

    names = [(internal, name) for internal, name in ctes.values()]
    return _display([*steps, *main_steps], names)
