"""The tables a query reads and the columns it uses from each (spec 019).

Metadata about the user's query only: sqlglot qualifies it against the loaded tables'
columns (aliases and unqualified names resolved, `*` expanded), and each scope then says
which of its sources it reads through which columns. No data is read. A query sqlglot
cannot qualify still gets its list of tables, without columns.
"""

from typing import Any

import sqlglot
from sqlglot import exp
from sqlglot.errors import SqlglotError
from sqlglot.optimizer.qualify import qualify
from sqlglot.optimizer.scope import Scope, traverse_scope

from sqlstepper.engine import Engine


def _position(node: exp.Expression) -> int:
    starts = [n.meta["start"] for n in node.walk() if "start" in n.meta]
    return min(starts, default=1 << 30)


def _entry(name: str, alias: str, kind: str, columns: list[str], at: int) -> dict[str, Any]:
    return {
        "name": name,
        "alias": None if alias == name else alias,
        "kind": kind,
        "columns": columns,
        "_at": at,
    }


def _fallback(tree: exp.Expression, loaded: dict[str, list[str]]) -> list[dict[str, Any]]:
    ctes = {c.alias.lower() for c in tree.find_all(exp.CTE)}
    return [
        _entry(
            t.name, t.alias_or_name, "cte" if t.name.lower() in ctes else "table", [], _position(t)
        )
        for t in tree.find_all(exp.Table)
        if t.name.lower() in loaded or t.name.lower() in ctes
    ]


def _from_scopes(tree: exp.Expression, loaded: dict[str, list[str]]) -> list[dict[str, Any]]:
    found: list[dict[str, Any]] = []
    for scope in traverse_scope(tree):
        for alias, (node, source) in scope.selected_sources.items():
            columns = [c.name for c in scope.columns if c.table == alias]
            if isinstance(source, exp.Table):
                name = source.name
                if name.lower() not in loaded:
                    continue
                order = loaded[name.lower()]
                columns = [c for c in order if c in set(columns)]
                found.append(_entry(name, alias, "table", columns, _position(source)))
            elif isinstance(source, Scope):
                kind = "cte" if isinstance(node, exp.Table) else "subquery"
                name = node.name if isinstance(node, exp.Table) else alias
                found.append(
                    _entry(name, alias, kind, list(dict.fromkeys(columns)), _position(node))
                )
    return found


def tables_used(sql: str, engine: Engine) -> list[dict[str, Any]]:
    """Per table, CTE or subquery the query reads, in written order: {name, alias, kind,
    columns}; one entry per table and alias."""
    try:
        tree = sqlglot.parse_one(sql, read="duckdb")
    except SqlglotError:
        return []
    if tree is None:
        return []
    loaded = {
        n.lower(): engine.columns_of(n) for n in engine.table_names() if not n.startswith("__")
    }
    try:
        schema = {n: dict.fromkeys(cols, "TEXT") for n, cols in loaded.items()}
        qualified = qualify(
            tree.copy(),
            schema=schema,
            dialect="duckdb",
            validate_qualify_columns=False,
            quote_identifiers=False,
        )
        found = _from_scopes(qualified, loaded)
    except (SqlglotError, KeyError, ValueError):
        found = _fallback(tree, loaded)

    merged: dict[tuple[str, str | None, str], dict[str, Any]] = {}
    for item in sorted(found, key=lambda t: t["_at"]):
        key = (item["name"].lower(), item["alias"], item["kind"])
        if key in merged:
            have = merged[key]["columns"]
            have.extend(c for c in item["columns"] if c not in have)
        else:
            merged[key] = item
    return [{k: v for k, v in t.items() if k != "_at"} for t in merged.values()]
