"""Turn a SELECT into logical steps; every step's table is computed by DuckDB (ADR 0001)."""

from dataclasses import dataclass, field
from typing import Any

import sqlglot
from sqlglot import exp
from sqlglot.errors import ParseError

from sqlstepper.engine import RID, Engine, strip_rid

# Select args the skeleton can step through; any other non-empty arg is unsupported.
_SUPPORTED_ARGS = {"expressions", "from_"}
_CLAUSE_NAMES = {
    "joins": "JOIN",
    "where": "WHERE",
    "group": "GROUP BY",
    "having": "HAVING",
    "qualify": "QUALIFY",
    "windows": "WINDOW",
    "order": "ORDER BY",
    "limit": "LIMIT",
    "offset": "OFFSET",
    "distinct": "DISTINCT",
    "with_": "WITH (CTE)",
}


class StepError(ValueError):
    kind = "error"


class SqlParseError(StepError):
    kind = "parse"


class NotSelect(StepError):
    kind = "not_select"


class UnsupportedFeature(StepError):
    kind = "unsupported"

    def __init__(self, feature: str) -> None:
        super().__init__(f"{feature} is not supported yet.")
        self.feature = feature


@dataclass
class Step:
    kind: str
    label: str
    sql: str
    columns: list[str]
    rows: list[list[Any]]
    row_status: list[str] = field(default_factory=list)


def _parse_select(sql: str) -> exp.Select:
    try:
        statements = [s for s in sqlglot.parse(sql, read="duckdb") if s is not None]
    except ParseError as e:
        raise SqlParseError(str(e)) from e
    if len(statements) != 1:
        raise NotSelect("Enter exactly one statement.")
    select = statements[0]
    if not isinstance(select, exp.Select):
        raise NotSelect("Only SELECT queries can be visualized.")
    for arg, value in select.args.items():
        if value and arg not in _SUPPORTED_ARGS:
            raise UnsupportedFeature(_CLAUSE_NAMES.get(arg, arg.upper()))
    if not select.args.get("from_"):
        raise UnsupportedFeature("SELECT without FROM")
    return select


def _projects_rid(select: exp.Select) -> bool:
    return any(isinstance(e, exp.Star) for e in select.expressions)


def _run_step(engine: Engine, kind: str, label: str, query: exp.Select, status: str) -> Step:
    """Run `query` with the hidden row id carried along; show the user only `query` itself."""
    executed = query if _projects_rid(query) else query.select(exp.column(RID), append=True)
    columns, rows = engine.run(executed.sql("duckdb"))
    table = strip_rid(columns, rows)
    return Step(
        kind, label, query.sql("duckdb"), table["columns"], table["rows"], [status] * len(rows)
    )


def build_steps(engine: Engine, sql: str) -> list[Step]:
    select = _parse_select(sql)
    from_clause = select.args["from_"]

    from_query = exp.select("*").from_(from_clause.this.copy())
    steps = [
        _run_step(engine, "from", f"FROM {from_clause.this.sql('duckdb')}", from_query, "added")
    ]

    projection = ", ".join(e.sql("duckdb") for e in select.expressions)
    steps.append(_run_step(engine, "select", f"SELECT {projection}", select, "kept"))
    return steps
