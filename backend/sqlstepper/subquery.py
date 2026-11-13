"""Non-correlated subqueries (spec 009): each one's own steps first, then the query uses it.

A subquery that does not read the outer row has one result for every row, so it is built
and kept like a CTE (cte.materialise) and the query reads that result: a derived table in
FROM / JOIN by its alias, an expression subquery (scalar, IN, EXISTS, ANY / ALL) through
a reference to its table, which DuckDB still evaluates for every row (ADR 0001).
"""

from collections.abc import Callable, Iterator
from typing import Any

import duckdb
import sqlglot
from sqlglot import exp

from sqlstepper.correlated import REGISTRY, Correlated, outer_refs, registered
from sqlstepper.cte import (
    RESULTS,
    display,
    drop,
    materialise,
    note_sources,
    quote,
    set_scope,
)
from sqlstepper.engine import RID, Engine
from sqlstepper.errors import StepError, UnsupportedFeature
from sqlstepper.grouping import show_value
from sqlstepper.paths import Path, path_of

from .i18n import t

_HOLDERS = (exp.Subquery, exp.Exists)


def _is_own(node: exp.Expression) -> bool:
    """A reference this module put in place of a subquery (a CTE's table is not one), or a
    correlated subquery already registered (spec 010)."""
    if registered(node) is not None:
        return True
    select = node if isinstance(node, exp.Select) else node.this
    source = select.args.get("from_") if isinstance(select, exp.Select) else None
    return bool(source) and isinstance(source.this, exp.Table) and source.this.name in RESULTS


def subqueries_in(node: exp.Expression | None) -> list[exp.Expression]:
    """Outermost subqueries inside `node` (not our own references), in reading order."""
    if node is None:
        return []
    if isinstance(node, _HOLDERS):
        return [] if _is_own(node) else [node]
    found = []
    for n in node.walk(
        bfs=False, prune=lambda n: n is not node and isinstance(n, (*_HOLDERS, exp.Select))
    ):
        if n is node:
            continue
        if isinstance(n, (*_HOLDERS, exp.Select)):
            if isinstance(n, exp.Select) and isinstance(n.parent, _HOLDERS):
                continue
            if not _is_own(n):
                found.append(n)
    return found


def _original_path(node: exp.Expression, main: exp.Select, wrapped: dict[int, str]) -> Path:
    """`node`'s path in the query as written: without the aliases put around unnamed
    SELECT subqueries (spec 012)."""
    path = path_of(node, main)
    if len(path) > 1 and path[0][0] == "expressions" and path[0][1] in wrapped:
        return (path[0], *path[2:])
    return path


def has_subqueries(select: exp.Select) -> bool:
    parts = [select.args.get(a) for a in ("from_", "where", "having", "qualify", "order", "group")]
    parts += [*select.expressions, *(select.args.get("joins") or [])]
    return any(subqueries_in(p) for p in parts if p is not None)


def _kind(node: exp.Expression) -> str:
    parent = node.parent
    if isinstance(node, exp.Exists):
        return "exists"
    if isinstance(parent, exp.In) and parent.args.get("query") is node:
        return "list"
    if isinstance(parent, exp.All):
        return "all"
    if isinstance(parent, exp.Any):
        return "any"
    return "scalar"


def _body(node: exp.Expression) -> exp.Select | exp.SetOperation:
    body = node if isinstance(node, exp.Select) else node.this
    if not isinstance(body, exp.Select | exp.SetOperation):
        raise UnsupportedFeature(f"{body.key.upper()} in a subquery")
    return body


def _is_correlated(engine: Engine, body: exp.Select | exp.SetOperation, whole: exp.Select) -> bool:
    """DuckDB decides: a body that cannot run alone while the whole query can reads the
    outer row (correlated). Anything else wrong is the user's error, reported as is."""
    try:
        engine.con.execute(f"DESCRIBE {body.sql('duckdb')}")
    except duckdb.Error:
        engine.con.execute(f"DESCRIBE {whole.sql('duckdb')}")
        return True
    return False


def _reference(internal: str, kind: str) -> exp.Select:
    columns = "1" if kind == "exists" else f'* EXCLUDE ("{RID}")'
    return sqlglot.parse_one(f"SELECT {columns} FROM {quote(internal)}", read="duckdb")


def _returns(kind: str, values: list[list[Any]]) -> dict[str, Any]:
    if kind == "scalar":
        return {"kind": "value", "value": values[0][0] if values else None}
    if kind == "exists":
        return {"kind": "rows", "count": len(values)}
    column = [row[0] for row in values]
    return {"kind": "list", "values": column, "has_null": None in column}


def _check_shape(kind: str, label: str, columns: int, rows: int) -> None:
    if kind == "exists":
        return
    use = {"scalar": t("một giá trị", "a value"), "list": "IN", "any": "ANY", "all": "ALL"}[kind]
    if columns != 1:
        raise StepError(
            t(
                f"{label} trả về {columns} cột, nhưng {use} cần đúng một cột.",
                f"{label} returns {columns} columns, but {use} needs exactly one.",
            )
        )
    if kind == "scalar" and rows > 1:
        raise StepError(
            t(
                f"{label} trả về {rows} dòng, nhưng một giá trị chỉ được có một dòng "
                "(không dòng nào thì là NULL).",
                f"{label} returns {rows} rows, but a value can only have one row "
                "(no row at all is NULL).",
            )
        )


def _output_names(engine: Engine, select: exp.Select) -> dict[int, str]:
    """DuckDB's names for SELECT expressions that hold a subquery and have no alias, so the
    result keeps the names the original query would give."""
    names = {}
    for i, e in enumerate(select.expressions):
        if not isinstance(e, exp.Alias) and subqueries_in(e):
            one = select.copy()
            one.set("expressions", [e.copy()])
            for arg in ("order", "limit", "offset", "distinct", "qualify"):
                one.set(arg, None)
            names[i] = engine.con.execute(f"DESCRIBE {one.sql('duckdb')}").fetchall()[0][0]
    return names


def build_subquery_steps(
    engine: Engine,
    select: exp.Select,
    build: Callable[[str], list[Any]],
    numbering: Iterator[int],
    outer_rows: dict[int, int],
) -> list[Any]:
    """Each non-correlated subquery's own steps, in reading order, then the query's own
    steps; correlated ones are registered and shown before the clause using them."""
    for arg, clause in (("order", "ORDER BY"), ("group", "GROUP BY")):
        if subqueries_in(select.args.get(arg)):
            raise UnsupportedFeature(f"subquery in {clause}")
    for join in select.args.get("joins") or []:
        if subqueries_in(join.args.get("on")):
            raise UnsupportedFeature("subquery in JOIN ON")

    main = select.copy()
    wrapped = _output_names(engine, select)
    for i, name in wrapped.items():
        # exp.alias_ would set a Subquery's own (table) alias; wrap it instead.
        e = main.expressions[i]
        e.replace(exp.Alias(this=e.copy(), alias=exp.to_identifier(name, quoted=True)))

    found: list[tuple[exp.Expression, str, str | None]] = []
    for holder in [h for h in [main.args.get("from_"), *(main.args.get("joins") or [])] if h]:
        if isinstance(holder.this, exp.Subquery):
            found.append((holder.this, "from", None))
        elif not isinstance(holder.this, exp.Table):
            raise UnsupportedFeature("table function or LATERAL in FROM")
    for arg, clause in (("where", "WHERE"), ("having", "HAVING"), ("qualify", "QUALIFY")):
        found += [(n, _kind(n), clause) for n in subqueries_in(main.args.get(arg))]
    for e in main.expressions:
        found += [(n, _kind(n), "SELECT") for n in subqueries_in(e)]

    created: list[str] = []
    steps: list[Any] = []
    names: list[tuple[str, str]] = []
    exact: list[tuple[str, str]] = []
    derived: dict[int, str] = {}
    select_notes: list[str] = []
    correlated: list[str] = []
    try:
        for node, kind, clause in found:
            body = _body(node)
            body_path = _original_path(body, main, wrapped)
            if _is_correlated(engine, body, select):
                if isinstance(body, exp.SetOperation):
                    raise UnsupportedFeature("set operation in a correlated subquery")
                if kind == "from":
                    raise UnsupportedFeature("correlated subquery in FROM (LATERAL)")
                if clause == "QUALIFY":
                    raise UnsupportedFeature("correlated subquery in QUALIFY")
                n = next(numbering)
                label = f"subquery {n}"
                key = body.sql("duckdb")
                REGISTRY[key] = Correlated(
                    label=label,
                    scope=f"{label} ({clause})",
                    kind=kind,
                    clause=clause,
                    body=body.copy(),
                    outer_refs=outer_refs(engine, body),
                    build=build,
                    body_path=body_path,
                    holder_path=_original_path(node, main, wrapped),
                    chosen=outer_rows.get(n, 0),
                )
                correlated.append(key)
                exact.append((key, label))
                if clause == "SELECT":
                    select_notes.append(
                        t(
                            f"{label} chạy một lần cho mỗi dòng (các bước của nó ở ngay trước)",
                            f"{label} runs once for each row (its steps come just before)",
                        )
                    )
                continue
            if kind == "from":
                name = node.alias or "unnamed_subquery"
                scope = label = name
                column_list = [c.name for c in node.args["alias"].columns] if node.alias else []
            else:
                n = next(numbering)
                name, label = f"subquery_{n}", f"subquery {n}"
                scope = f"{label} ({clause})"
                column_list = []
            body_sql = body.sql("duckdb")
            own_steps = build(body_sql, body_path)
            set_scope(own_steps, scope)
            done = materialise(
                engine,
                name,
                "from" if kind == "from" else "subquery",
                body_sql,
                own_steps,
                column_list,
                created,
            )
            names.append((done.internal, name))
            if kind == "from":
                table = exp.Table(
                    this=exp.to_identifier(done.internal),
                    alias=exp.TableAlias(
                        this=exp.to_identifier(name),
                        columns=[exp.to_identifier(c) for c in column_list],
                    ),
                )
                derived[id(table)] = name
                node.replace(table)
            else:
                _check_shape(kind, label, len(done.result["columns"]), len(done.values))
                returns = _returns(kind, done.values)
                done.result["returns"] = returns
                RESULTS[done.internal] = {"label": label, **returns}
                ref = _reference(done.internal, kind)
                exact.append((ref.sql("duckdb"), label))
                if isinstance(node, exp.Exists):
                    node.replace(exp.Exists(this=ref))
                elif isinstance(node, exp.Select):
                    node.replace(ref)
                else:
                    node.replace(exp.Subquery(this=ref))
                if clause == "SELECT" and kind == "scalar":
                    select_notes.append(f"{label} = {show_value(returns['value'])}")
            steps.extend(done.steps)

        main_steps = build(main.sql("duckdb"))
    finally:
        drop(engine, created)
        for key in correlated:
            REGISTRY.pop(key, None)

    holders = [main.args.get("from_"), *(main.args.get("joins") or [])]
    sources = [h.this for h in holders if h is not None]
    by_position = {i: derived.get(id(s)) for i, s in enumerate(sources)}
    position = {id(s): i for i, s in enumerate(sources)}
    note_sources(
        main_steps,
        main,
        lambda s: by_position.get(position.get(id(s), -1)),
        lambda name: t(
            f"kết quả của một truy vấn con (do các bước dưới {name} tạo ra)",
            f"a subquery's result (built by the steps under {name})",
        ),
    )
    if select_notes:
        for step in main_steps:
            if step.scope is None and step.kind == "select":
                step.detail = {
                    **(step.detail or {}),
                    "notes": [*((step.detail or {}).get("notes") or []), *select_notes],
                }
    return display([*steps, *main_steps], names, exact)
