"""Named results (specs 008, 009): CTEs and subqueries, each computed once before the query.

Each is built by the same pipeline on its own body; its last step's kept rows, which DuckDB
computed (ADR 0001), go into a temp table `__cte_<n>_<name>` that the rest of the query
reads. References are rewritten on the AST, internal names are rewritten back to display
names in everything shown, and the temp tables are dropped afterwards.
"""

import itertools
import re
from collections.abc import Callable
from dataclasses import dataclass, fields, is_dataclass
from typing import Any

from sqlglot import exp

from sqlstepper.engine import RID, Engine, is_hidden
from sqlstepper.errors import UnsupportedFeature

from .i18n import t

_counter = itertools.count()

# What each expression subquery returned, by temp table, for the reasons of the steps that
# use it (spec 009). Entries live while their temp table does.
RESULTS: dict[str, dict[str, Any]] = {}


def quote(name: str) -> str:
    return '"' + name.replace('"', '""') + '"'


@dataclass
class Materialised:
    internal: str
    steps: list[Any]
    result: dict[str, Any]
    values: list[list[Any]]


def set_scope(steps: list[Any], scope: str) -> None:
    for step in steps:
        # Steps of a WITH or subquery nested in a body keep their inner scope.
        if step.scope is None:
            step.scope = scope


def materialise(
    engine: Engine,
    name: str,
    kind: str,
    body_sql: str,
    own_steps: list[Any],
    column_list: list[str],
    created: list[str],
) -> Materialised:
    """Keep the result of `body_sql`, whose own steps are `own_steps`, as a temp table."""

    # The table: the last step's kept rows, in that step's order, with the types DuckDB
    # gives the body (and the column list, when there is one).
    renamed = f"AS __s({', '.join(map(quote, column_list))})" if column_list else ""
    # A body like `SELECT * FROM orders` also brings our hidden row ids; the last step
    # leaves them out, and so does the table.
    described = [
        d
        for d in engine.con.execute(f"DESCRIBE SELECT * FROM ({body_sql}) {renamed}").fetchall()
        if not is_hidden(d[0])
    ]
    last = own_steps[-1]
    values = [
        list(row) for row, st in zip(last.rows, last.row_status, strict=True) if st != "removed"
    ]
    internal = f"__cte_{next(_counter)}_{name}"
    definition = ", ".join([f'"{RID}" BIGINT', *(f"{quote(c)} {t}" for c, t, *_ in described)])
    engine.con.execute(f"CREATE TEMP TABLE {quote(internal)} ({definition})")
    created.append(internal)
    if values:
        placeholders = ", ".join("?" * (len(described) + 1))
        engine.con.executemany(
            f"INSERT INTO {quote(internal)} VALUES ({placeholders})",
            [[i + 1, *row] for i, row in enumerate(values)],
        )
    result: dict[str, Any] = {
        "name": name,
        "kind": kind,
        "columns": [d[0] for d in described],
        "rows": len(values),
        "notes": [],
    }
    last.detail = {**(last.detail or {}), "cte_result": result}
    return Materialised(internal, own_steps, result, values)


def drop(engine: Engine, created: list[str]) -> None:
    for internal in created:
        RESULTS.pop(internal, None)
        engine.con.execute(f"DROP TABLE IF EXISTS {quote(internal)}")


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


def display(value: Any, names: list[tuple[str, str]], exact: list[tuple[str, str]] = ()) -> Any:
    """Rewrite internal temp-table names (and whole references, `exact`) to display names in
    every string of a step tree."""
    if isinstance(value, str):
        for text, shown in exact:
            value = value.replace(text, shown)
        for internal, name in names:
            value = re.sub(
                rf'"?{re.escape(internal)}"?(?:\s+AS)?\s+{re.escape(name)}\b', name, value
            )
            value = re.sub(rf'"?{re.escape(internal)}"?', name, value)
        return value
    if isinstance(value, list):
        return [display(v, names, exact) for v in value]
    if isinstance(value, dict):
        return {k: display(v, names, exact) for k, v in value.items()}
    if is_dataclass(value) and not isinstance(value, type):
        for f in fields(value):
            setattr(value, f.name, display(getattr(value, f.name), names, exact))
        return value
    return value


def note_sources(
    steps: list[Any], select: exp.Select, name_of: Callable[[exp.Expression], str | None], what
) -> None:
    """FROM / JOIN steps of `select` (scope None) whose source is a CTE or a subquery say so,
    and name it for the UI to link. `what(name)` describes the source."""
    if not isinstance(select, exp.Select):
        return  # a set operation: its queries are groups of their own (spec 011)
    holders = [select.args.get("from_"), *(select.args.get("joins") or [])]
    sources = [h.this for h in holders if h is not None]
    reading = [s for s in steps if s.scope is None and s.kind in ("from", "join")]
    for step, source in zip(reading, sources, strict=False):
        name = name_of(source)
        if name is None:
            continue
        detail = step.detail or {}
        step.detail = {
            **detail,
            "cte_source": name,
            "notes": [
                *(detail.get("notes") or []),
                t(
                    f"{name} là {what(name)}, không phải bảng đã nạp",
                    f"{name} is {what(name)}, not a loaded table",
                ),
            ],
        }


def _recursive():
    # Imported here: recursive.py builds on this module's helpers.
    from sqlstepper import recursive

    return recursive


def is_recursive(cte: exp.CTE) -> bool:
    return _recursive().is_recursive(cte)


def build_recursive(*args: Any) -> Any:
    return _recursive().build_recursive(*args)


def build_cte_steps(
    engine: Engine,
    select: exp.Select,
    build: Callable[..., list[Any]],
    rounds: dict[str, int] | None = None,
    make_step: Callable[..., Any] | None = None,
) -> list[Any]:
    """Each CTE's own steps, in written order, then the main query's steps, in one list.

    Every step carries `scope` (the CTE it builds, None for the main query); the last step
    of a CTE carries `cte_result` (its table's name, columns, size and readers)."""
    with_ = select.args["with_"]
    if with_.args.get("search") or with_.args.get("cycle"):
        raise UnsupportedFeature("SEARCH / CYCLE in WITH RECURSIVE")
    rounds = rounds or {}
    loaded = {n.lower() for n in engine.table_names()}
    ctes: dict[str, tuple[str, str]] = {}
    reads: dict[str, list[str | None]] = {}
    created: list[str] = []
    steps: list[Any] = []
    results: list[tuple[str, dict[str, Any]]] = []
    # Recursive CTEs: the temp tables holding each round's input, shown under its name.
    inputs: list[tuple[str, str]] = []

    def cte_name(known: dict[str, tuple[str, str]]):
        def name_of(source: exp.Expression) -> str | None:
            if isinstance(source, exp.Table) and not source.args.get("db"):
                found = known.get(source.name.lower())
                return found[1] if found else None
            return None

        return name_of

    def what(name: str) -> str:
        return t(f"một CTE (kết quả của WITH {name})", f"a CTE (the result of WITH {name})")

    try:
        for i, cte in enumerate(with_.expressions):
            name = cte.alias
            if name.startswith("__"):
                raise UnsupportedFeature("CTE names starting with __")
            known = dict(ctes)
            if with_.args.get("recursive") and is_recursive(cte):
                # A recursive CTE: round by round (spec 021).
                done_r = build_recursive(
                    engine,
                    cte,
                    (("with_", None), ("expressions", i), ("this", None)),
                    ctes,
                    reads,
                    build,
                    make_step,
                    rounds.get(name.lower()),
                    created,
                )
                note_sources(done_r.steps, cte.this, cte_name(known), what)
                ctes[name.lower()] = (done_r.internal, name)
                inputs.extend((t, name) for t in done_r.inputs)
                results.append((name.lower(), done_r.result))
                steps.extend(done_r.steps)
                continue
            body_sql = _rewrite(cte.this.copy(), ctes, reads, name).sql("duckdb")
            own_steps = build(body_sql, (("with_", None), ("expressions", i), ("this", None)))
            note_sources(own_steps, cte.this, cte_name(known), what)
            set_scope(own_steps, name)
            column_list = [c.name for c in cte.args["alias"].columns or []]
            done = materialise(engine, name, "cte", body_sql, own_steps, column_list, created)
            ctes[name.lower()] = (done.internal, name)
            if name.lower() in loaded:
                done.result["notes"].append(
                    t(
                        f"CTE này che bảng đã nạp {name} trong câu lệnh này",
                        f"this CTE hides the loaded table {name} in this query",
                    )
                )
            results.append((name.lower(), done.result))
            steps.extend(done.steps)

        main = select.copy()
        main.set("with_", None)
        main = _rewrite(main, ctes, reads, None)
        main_steps = build(main.sql("duckdb"))
        note_sources(main_steps, select, cte_name(ctes), what)
    finally:
        drop(engine, created)

    for key, result in results:
        readers = reads.get(key, [])
        result["reads"] = len(readers)
        result["read_by"] = list(dict.fromkeys(readers))
        if not readers:
            result["notes"].append(
                t(
                    "không được dùng: không phần nào của câu lệnh đọc CTE này",
                    "not used: nothing in the query reads this CTE",
                )
            )

    names = [(internal, name) for internal, name in ctes.values()] + inputs
    return display([*steps, *main_steps], names)
