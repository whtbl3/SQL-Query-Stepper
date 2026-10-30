"""Turn a SELECT into logical steps; every step's table is computed by DuckDB (ADR 0001)."""

from dataclasses import dataclass, field
from typing import Any

import sqlglot
from sqlglot import exp
from sqlglot.errors import ParseError

from sqlstepper.engine import RID, Engine, row_ids, strip_rid
from sqlstepper.errors import NotSelect, SqlParseError, StepError, UnsupportedFeature
from sqlstepper.joins import JoinSpec, Source, StepTable, explain_join, parse_sources

__all__ = ["NotSelect", "SqlParseError", "Step", "StepError", "UnsupportedFeature", "build_steps"]

MAX_STEP_ROWS = 10_000

# Select args we can step through; any other non-empty arg is unsupported.
_SUPPORTED_ARGS = {"expressions", "from_", "joins"}
_CLAUSE_NAMES = {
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


class TooManyRows(StepError):
    kind = "too_large"


@dataclass
class Step:
    kind: str
    label: str
    sql: str
    columns: list[str]
    rows: list[list[Any]]
    row_status: list[str] = field(default_factory=list)
    reasons: list[str | None] = field(default_factory=list)
    # Join queries: the alias of each source table, and per row its row number in each.
    source_names: list[str] = field(default_factory=list)
    sources: list[list[int | None]] = field(default_factory=list)
    detail: dict[str, Any] | None = None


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


def _fetch(engine: Engine, query: exp.Select) -> tuple[list[str], list[tuple[Any, ...]]]:
    """Run a step query, refusing steps too large to read."""
    columns, rows = engine.run(query.limit(MAX_STEP_ROWS + 1).sql("duckdb"))
    if len(rows) > MAX_STEP_ROWS:
        raise TooManyRows(
            f"This step has more than {MAX_STEP_ROWS:,} rows. "
            "Use smaller tables or a narrower join condition."
        )
    return columns, rows


def _run_step(engine: Engine, kind: str, label: str, query: exp.Select, status: str) -> Step:
    """Run `query` with the hidden row id carried along; show the user only `query` itself."""
    executed = query if _projects_rid(query) else query.select(exp.column(RID), append=True)
    columns, rows = _fetch(engine, executed)
    table = strip_rid(columns, rows)
    return Step(
        kind,
        label,
        query.sql("duckdb"),
        table["columns"],
        table["rows"],
        [status] * len(rows),
        [None] * len(rows),
    )


# ---------- Join queries ----------


def _rid_alias(index: int) -> str:
    return f"{RID}_{index}"


def _so_far(select: exp.Select, sources: list[Source], join_count: int) -> exp.Select:
    """FROM plus the first `join_count` joins, every column qualified, row ids appended."""
    used = sources[: join_count + 1]
    projections: list[exp.Expression] = [
        exp.column(c, table=s.alias, quoted=True).as_(f"{s.alias}.{c}", quoted=True)
        for s in used
        for c in s.columns
    ]
    projections += [
        exp.column(RID, table=s.alias, quoted=True).as_(_rid_alias(i)) for i, s in enumerate(used)
    ]
    query = exp.select(*projections).from_(select.args["from_"].this.copy())
    for join in select.args["joins"][:join_count]:
        query = query.join(join.copy())
    return query.order_by(*(f"{_rid_alias(i)} NULLS LAST" for i in range(len(used))))


def _join_status(rids: list[int | None]) -> str:
    left, right = rids[:-1], rids[-1]
    return "null_extended" if right is None or all(r is None for r in left) else "matched"


def _source_table(engine: Engine, node: exp.Expression, source: Source) -> StepTable:
    """All rows of one joined table, with the same qualified names as the join step."""
    query = (
        exp.select(
            *(
                exp.column(c, table=source.alias, quoted=True).as_(
                    f"{source.alias}.{c}", quoted=True
                )
                for c in source.columns
            ),
            exp.column(RID, table=source.alias, quoted=True).as_(_rid_alias(0)),
        )
        .from_(node.copy())
        .order_by(_rid_alias(0))
    )
    columns, rows = _fetch(engine, query)
    table = strip_rid(columns, rows)
    return StepTable(table["columns"], table["rows"], row_ids(columns, rows))


def _run_join_queries(
    engine: Engine, select: exp.Select, first: Source, joins: list[JoinSpec]
) -> list[Step]:
    sources = [first, *(j.source for j in joins)]
    steps: list[Step] = []
    before: StepTable | None = None
    for count in range(len(joins) + 1):
        query = _so_far(select, sources, count)
        columns, rows = _fetch(engine, query)
        table = strip_rid(columns, rows)
        after = StepTable(table["columns"], table["rows"], row_ids(columns, rows))
        names = [s.alias for s in sources[: count + 1]]
        if before is None:
            step = Step(
                "from",
                f"FROM {first.display()}",
                query.sql("duckdb"),
                after.columns,
                after.rows,
                ["added"] * len(rows),
                [None] * len(rows),
                names,
                after.rids,
            )
        else:
            spec = joins[count - 1]
            status = [_join_status(r) for r in after.rids]
            right = _source_table(engine, select.args["joins"][count - 1].this, spec.source)
            reasons, unmatched = explain_join(spec, sources[:count], before, after, right, status)
            step = Step(
                "join",
                spec.label,
                query.sql("duckdb"),
                after.columns,
                after.rows,
                status,
                reasons,
                names,
                after.rids,
                {"join_type": spec.join_type, "unmatched": unmatched},
            )
        steps.append(step)
        before = after
    return steps


def _final_select(engine: Engine, select: exp.Select, sources: list[Source]) -> Step:
    executed = select.copy()
    if not _projects_rid(executed):
        executed = executed.select(
            *(
                exp.column(RID, table=s.alias, quoted=True).as_(_rid_alias(i))
                for i, s in enumerate(sources)
            ),
            append=True,
        )
    executed = executed.order_by(
        *(
            exp.column(RID, table=s.alias, quoted=True).sql("duckdb") + " NULLS LAST"
            for s in sources
        )
    )
    columns, rows = _fetch(engine, executed)
    table = strip_rid(columns, rows)
    projection = ", ".join(e.sql("duckdb") for e in select.expressions)
    return Step(
        "select",
        f"SELECT {projection}",
        select.sql("duckdb"),
        table["columns"],
        table["rows"],
        ["kept"] * len(rows),
        [None] * len(rows),
        [s.alias for s in sources],
        row_ids(columns, rows),
    )


def build_steps(engine: Engine, sql: str) -> list[Step]:
    select = _parse_select(sql)
    if select.args.get("joins"):
        first, joins = parse_sources(select, engine.columns_of)
        steps = _run_join_queries(engine, select, first, joins)
        steps.append(_final_select(engine, select, [first, *(j.source for j in joins)]))
        return steps

    # Single table: DuckDB reads FROM as written (and blocks table functions on files).
    source = select.args["from_"].this
    from_query = exp.select("*").from_(source.copy())
    projection = ", ".join(e.sql("duckdb") for e in select.expressions)
    return [
        _run_step(engine, "from", f"FROM {source.sql('duckdb')}", from_query, "added"),
        _run_step(engine, "select", f"SELECT {projection}", select, "kept"),
    ]
