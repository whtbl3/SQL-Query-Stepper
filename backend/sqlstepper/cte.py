"""CTEs (spec 008): each CTE's own steps come first in the pipeline, then the rest reads it.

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

from sqlstepper.engine import RID, Engine, is_hidden
from sqlstepper.errors import UnsupportedFeature

_counter = itertools.count()


def _quote(name: str) -> str:
    return '"' + name.replace('"', '""') + '"'


def _rewrite(
    node: exp.Expression,
    ctes: dict[str, tuple[str, str]],
    reads: dict[str, list[str | None]],
    reader: str | None,
):
    """Point table references named like a CTE at its temp table, keeping the CTE's name as
    alias; record who reads each CTE (`reader`: a CTE's name, None for the main query)."""

    def replace(n: exp.Expression) -> exp.Expression:
        if isinstance(n, exp.Table) and not n.args.get("db") and n.name.lower() in ctes:
            internal, name = ctes[n.name.lower()]
            reads.setdefault(n.name.lower(), []).append(reader)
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


def _note_sources(steps: list[Any], select: exp.Select, ctes: dict[str, tuple[str, str]]):
    """FROM / JOIN steps whose source is a CTE say so, and name it for the UI to link."""
    sources = [select.args["from_"].this, *(j.this for j in select.args.get("joins") or [])]
    reading = [s for s in steps if s.kind in ("from", "join")]
    for step, source in zip(reading, sources, strict=False):
        if isinstance(source, exp.Table) and not source.args.get("db"):
            if source.name.lower() not in ctes:
                continue
            name = ctes[source.name.lower()][1]
            detail = step.detail or {}
            note = f"{name} is a CTE (the result of WITH {name}), not a loaded table"
            step.detail = {
                **detail,
                "cte_source": name,
                "notes": [*(detail.get("notes") or []), note],
            }


def build_cte_steps(
    engine: Engine, select: exp.Select, build: Callable[[str], list[Any]]
) -> list[Any]:
    """Each CTE's own steps, in written order, then the main query's steps, in one list.

    Every step carries `scope` (the CTE it builds, None for the main query); the last step
    of a CTE carries `cte_result` (its table's name, columns, size and readers)."""
    with_ = select.args["with_"]
    if with_.args.get("recursive"):
        raise UnsupportedFeature("WITH RECURSIVE")
    loaded = {n.lower() for n in engine.table_names()}
    ctes: dict[str, tuple[str, str]] = {}
    reads: dict[str, list[str | None]] = {}
    created: list[str] = []
    steps: list[Any] = []
    results: list[tuple[str, dict[str, Any]]] = []
    try:
        for cte in with_.expressions:
            name = cte.alias
            if name.startswith("__"):
                raise UnsupportedFeature("CTE names starting with __")
            if not isinstance(cte.this, exp.Select):
                raise UnsupportedFeature("set operation in a CTE")
            known = dict(ctes)
            body = _rewrite(cte.this.copy(), ctes, reads, name)
            body_sql = body.sql("duckdb")
            own_steps = build(body_sql)
            _note_sources(own_steps, cte.this, known)
            for step in own_steps:
                # Steps of a WITH nested in this body keep their inner name.
                if step.scope is None:
                    step.scope = name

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
            notes = []
            if name.lower() in loaded:
                notes.append(f"this CTE hides the loaded table {name} for this query")
            result = {
                "name": name,
                "columns": [d[0] for d in described],
                "rows": len(values),
                "notes": notes,
            }
            last.detail = {**(last.detail or {}), "cte_result": result}
            results.append((name.lower(), result))
            steps.extend(own_steps)

        main = select.copy()
        main.set("with_", None)
        main = _rewrite(main, ctes, reads, None)
        main_steps = build(main.sql("duckdb"))
        _note_sources(main_steps, select, ctes)
    finally:
        for internal in created:
            engine.con.execute(f"DROP TABLE IF EXISTS {_quote(internal)}")

    for key, result in results:
        readers = reads.get(key, [])
        result["reads"] = len(readers)
        result["read_by"] = list(dict.fromkeys(readers))
        if not readers:
            result["notes"].append("not used: nothing in the query reads this CTE")

    names = [(internal, name) for internal, name in ctes.values()]
    return _display([*steps, *main_steps], names)
