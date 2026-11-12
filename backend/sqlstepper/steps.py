"""Turn a SELECT into logical steps; every step's table is computed by DuckDB (ADR 0001)."""

import itertools
from collections.abc import Callable, Iterator
from dataclasses import asdict, dataclass, field
from typing import Any

import duckdb
import sqlglot
from sqlglot import exp
from sqlglot.errors import ParseError

from sqlstepper.correlated import correlated_in, per_row_steps
from sqlstepper.cte import build_cte_steps
from sqlstepper.engine import RID, Engine, is_hidden, row_ids, strip_rid
from sqlstepper.errors import NotSelect, SqlParseError, StepError, UnsupportedFeature
from sqlstepper.grouping import (
    GroupingSpec,
    aggregate_argument,
    calculation,
    columns_read,
    group_notes,
    parse_grouping,
)
from sqlstepper.highlight import add_highlights
from sqlstepper.joins import (
    JoinSpec,
    Source,
    StepTable,
    explain_join,
    match_groups,
    parse_sources,
    sql_literal,
)
from sqlstepper.lineage import column_lineage
from sqlstepper.meaning import add_meanings, schema_of
from sqlstepper.paths import Path
from sqlstepper.setop import build_setop_steps
from sqlstepper.subquery import build_subquery_steps, has_subqueries
from sqlstepper.tail import (
    TailRows,
    build_tail,
    distinct_rows,
    distinct_window,
    expressions_shown,
    order_rows,
    ordered_sql,
    previous_rows,
    select_rows,
)
from sqlstepper.values import build_values_steps, has_values
from sqlstepper.where import (
    COMPARISONS as _COMPARISONS,
)
from sqlstepper.where import (
    WhereValues,
    check_supported,
    expand_aliases,
    explain_where,
    left_operand,
    own_result,
    split_parts,
)
from sqlstepper.window import (
    WindowGroup,
    explain_window,
    find_windows,
    frame_text,
    function_view,
    group_projections,
    group_windows,
    uses_frame,
    with_name,
)

from .i18n import t

__all__ = ["NotSelect", "SqlParseError", "Step", "StepError", "UnsupportedFeature", "build_steps"]

MAX_STEP_ROWS = 10_000

# Select args we can step through; any other non-empty arg is unsupported.
_SUPPORTED_ARGS = {
    "expressions",
    "from_",
    "joins",
    "where",
    "group",
    "having",
    "distinct",
    "order",
    "limit",
    "offset",
    "windows",
    "qualify",
    "with_",
}
_CLAUSE_NAMES = {}
_SET_OPERATION_ARGS = {"this", "expression", "distinct", "with_", "order", "limit", "offset"}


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
    # CTE queries: the CTE this step builds (None: the main query).
    scope: str | None = None
    # The part of the user's SQL this step runs (spec 012): {main, reads, context}.
    highlight: dict[str, list[list[int]]] | None = None
    # What the step does, in one plain sentence (spec 028).
    meaning: str | None = None


@dataclass
class Choices:
    outer_rows: dict[int, int]
    rounds: dict[str, int]


def _parse_query(sql: str) -> exp.Select | exp.SetOperation:
    """One SELECT, or a set operation whose every part is a SELECT (spec 011)."""
    try:
        statements = [s for s in sqlglot.parse(sql, read="duckdb") if s is not None]
    except ParseError as e:
        raise SqlParseError(str(e)) from e
    if len(statements) != 1:
        raise NotSelect(t("Hãy nhập đúng một câu lệnh.", "Enter exactly one statement."))
    query = statements[0]
    if isinstance(query, exp.SetOperation):
        _check_set_operation(query)
    elif isinstance(query, exp.Select):
        _check_select(query)
    else:
        raise NotSelect(
            t(
                "Chỉ xem từng bước được với câu lệnh SELECT.",
                "Only SELECT queries can be visualized.",
            )
        )
    return query


# Public for the practice check (spec 040): the same rule decides what may run.
parse_query = _parse_query


def _parse_select(sql: str) -> exp.Select:
    query = _parse_query(sql)
    if not isinstance(query, exp.Select):
        raise NotSelect(
            t(
                "Chỉ xem từng bước được với câu lệnh SELECT.",
                "Only SELECT queries can be visualized.",
            )
        )
    return query


def _check_select(select: exp.Select) -> None:
    for arg, value in select.args.items():
        if value and arg not in _SUPPORTED_ARGS:
            raise UnsupportedFeature(_CLAUSE_NAMES.get(arg, arg.upper()))


def _check_set_operation(node: exp.SetOperation) -> None:
    if node.args.get("by_name"):
        raise UnsupportedFeature(f"{node.key.upper()} BY NAME")
    for arg, value in node.args.items():
        if value and arg not in _SET_OPERATION_ARGS:
            raise UnsupportedFeature(f"{arg.upper()} in {node.key.upper()}")
    for side in (node.this, node.expression):
        part = side.this if isinstance(side, exp.Subquery) else side
        if isinstance(part, exp.SetOperation):
            if any(part.args.get(a) for a in ("order", "limit", "offset")):
                raise UnsupportedFeature("ORDER BY / LIMIT on a parenthesised set operation")
            _check_set_operation(part)
        elif isinstance(part, exp.Select):
            _check_select(part)
        else:
            raise NotSelect(
                t(
                    "Mỗi phần của UNION / INTERSECT / EXCEPT phải là một câu SELECT.",
                    "Every part of UNION / INTERSECT / EXCEPT must be a SELECT.",
                )
            )


def _projects_rid(select: exp.Select) -> bool:
    return any(isinstance(e, exp.Star) for e in select.expressions)


def _fetch(engine: Engine, query: exp.Select) -> tuple[list[str], list[tuple[Any, ...]]]:
    """Run a step query, refusing steps too large to read."""
    columns, rows = engine.run(query.limit(MAX_STEP_ROWS + 1).sql("duckdb"))
    if len(rows) > MAX_STEP_ROWS:
        raise TooManyRows(
            t(
                f"Bước này có hơn {MAX_STEP_ROWS:,} dòng. ",
                f"This step has more than {MAX_STEP_ROWS:,} rows. ",
            )
            + t(
                "Hãy dùng bảng nhỏ hơn hoặc điều kiện nối chặt hơn.",
                "Use smaller tables or a narrower join condition.",
            )
        )
    return columns, rows


def _run_text(engine: Engine) -> Callable[[str], tuple[list[str], list[tuple[Any, ...]]]]:
    """Run SQL text (already ordered), refusing steps too large to read."""

    def run(sql: str) -> tuple[list[str], list[tuple[Any, ...]]]:
        columns, rows = engine.run(f"{sql} LIMIT {MAX_STEP_ROWS + 1}")
        if len(rows) > MAX_STEP_ROWS:
            raise TooManyRows(
                t(
                    f"Bước này có hơn {MAX_STEP_ROWS:,} dòng. ",
                    f"This step has more than {MAX_STEP_ROWS:,} rows. ",
                )
                + t(
                    "Hãy dùng bảng nhỏ hơn hoặc điều kiện nối chặt hơn.",
                    "Use smaller tables or a narrower join condition.",
                )
            )
        return columns, rows

    return run


def _select_step(
    engine: Engine,
    select: exp.Select,
    previous: Step,
    row_id_exprs: list[exp.Expression],
    group_keys: list[exp.Expression] | None,
) -> Step:
    """Output columns computed for every row (or group) of the previous step."""
    run = _run_text(engine)
    tail = _tail(engine, select, row_id_exprs, group_keys)
    values, identities, _ = select_rows(run, tail)
    key_count = None if group_keys is None else len(group_keys)
    return Step(
        "select",
        # Output names, not expressions: short, and the same names the user will read.
        f"SELECT {', '.join(tail.names)}",
        "",
        tail.names,
        values,
        ["kept"] * len(values),
        [None] * len(values),
        [],
        [],
        {
            "previous_rows": previous_rows(identities, previous.sources, previous.rows, key_count),
            "expressions": expressions_shown(select) or [None] * len(tail.names),
            # Spec 041: the columns this step receives, and which ones each output reads.
            "columns_in": list(previous.columns),
            "lineage": [asdict(x) for x in column_lineage(select, previous.columns)],
        },
    )


def _ordering(select: exp.Select) -> list[exp.Ordered]:
    order = select.args.get("order")
    return list(order.expressions) if order else []


def _distinct_on(select: exp.Select) -> list[exp.Expression] | None:
    distinct = select.args.get("distinct")
    on = distinct.args.get("on") if distinct else None
    return list(on.expressions) if on is not None else None


def _tail(
    engine: Engine,
    select: exp.Select,
    row_id_exprs: list[exp.Expression],
    group_keys: list[exp.Expression] | None,
) -> TailRows:
    """T for this query, with the ORDER BY keys first and then any DISTINCT ON keys."""
    keys = [o.this for o in _ordering(select)] + (_distinct_on(select) or [])
    return build_tail(
        lambda sql: engine.run(f"{sql} LIMIT 0")[0], select, row_id_exprs, group_keys, keys
    )


def _distinct_step(
    engine: Engine,
    select: exp.Select,
    select_step: Step,
    row_id_exprs: list[exp.Expression],
    group_keys: list[exp.Expression] | None,
) -> Step:
    """Every row of the SELECT step; rows equal to an earlier kept row are removed."""
    run = _run_text(engine)
    tail = _tail(engine, select, row_id_exprs, group_keys)
    ordering = _ordering(select)
    on = _distinct_on(select)
    order_refs = tail.keys[: len(ordering)]
    on_refs = tail.keys[len(ordering) :] if on is not None else None
    ranks, firsts = distinct_rows(run, tail, on_refs, ordered_sql(order_refs, ordering))

    kept = [r == 1 for r in ranks]
    if on is None:
        label = "DISTINCT"
        reasons = [
            None if k else t(f"giống dòng #{f}", f"same as row #{f}")
            for k, f in zip(kept, firsts, strict=True)
        ]
    else:
        on_text = ", ".join(e.sql("duckdb") for e in on)
        label = f"DISTINCT ON ({on_text})"
        reasons = [
            None
            if k
            else t(
                f"dòng #{f} đứng trước với cùng {on_text}",
                f"row #{f} comes first for the same {on_text}",
            )
            for k, f in zip(kept, firsts, strict=True)
        ]

    notes: list[str] = []
    removed_with_null = any(
        not k and any(v is None for v in row) for k, row in zip(kept, select_step.rows, strict=True)
    )
    if on is None and removed_with_null:
        notes.append(
            t(
                "DISTINCT coi các NULL là bằng nhau, nên "
                "các dòng chỉ khác nhau ở NULL được tính là ",
                "DISTINCT treats NULLs as equal, so rows that differ only in NULLs count as ",
            )
            + t(
                "trùng (khác với WHERE, nơi NULL = NULL không phải TRUE)",
                "duplicates (unlike WHERE, where NULL = NULL is not TRUE)",
            )
        )
    if on is not None and not ordering:
        notes.append(
            t(
                "không có ORDER BY thì dòng nào đứng đầu cho mỗi khóa không được đảm bảo",
                "without ORDER BY, which row comes first for each key is not guaranteed",
            )
        )
    return Step(
        "distinct",
        label,
        "",
        select_step.columns,
        select_step.rows,
        ["kept" if k else "removed" for k in kept],
        reasons,
        [],
        [],
        {"notes": notes},
    )


def _order_step(
    engine: Engine,
    select: exp.Select,
    row_id_exprs: list[exp.Expression],
    group_keys: list[exp.Expression] | None,
) -> Step:
    """The rows still in the query (after DISTINCT), in ORDER BY order."""
    run = _run_text(engine)
    tail = _tail(engine, select, row_id_exprs, group_keys)
    ordering = _ordering(select)
    key_refs = tail.keys[: len(ordering)]
    order_by = ordered_sql(key_refs, ordering)
    distinct = None
    if select.args.get("distinct"):
        on = _distinct_on(select)
        on_refs = tail.keys[len(ordering) :] if on is not None else None
        distinct = distinct_window(tail, on_refs, order_by)
    rows = order_rows(run, tail, key_refs, order_by, distinct)

    key_columns = [tail.outputs.index(r) for r in key_refs if r in tail.outputs]
    # Per sort column above: DESC or not, and its place among the sort keys (1 = first).
    sort_desc = [
        bool(o.args.get("desc"))
        for o, r in zip(ordering, key_refs, strict=True)
        if r in tail.outputs
    ]
    sort_rank = [k + 1 for k, r in enumerate(key_refs) if r in tail.outputs]
    extra_keys = [
        o.this.sql("duckdb")
        for o, r in zip(ordering, key_refs, strict=True)
        if r.startswith("__ord_")
    ]
    ties = [n > 1 for n in rows.tie_counts]

    # Which sort keys hold a NULL in some row, read from the values DuckDB returned.
    def key_values(k: int) -> list[Any]:
        ref = key_refs[k]
        if ref in tail.outputs:
            return [row[tail.outputs.index(ref)] for row in rows.values]
        return rows.extra[[r for r in key_refs if r.startswith("__ord_")].index(ref)]

    notes: list[str] = []
    if any(None in key_values(k) and not o.args.get("nulls_first") for k, o in enumerate(ordering)):
        notes.append(
            t(
                "DuckDB đặt NULL cuối cùng theo cả hai "
                "chiều, kể cả với DESC (PostgreSQL đặt chúng ",
                "DuckDB puts NULLs last in both directions, also with DESC (PostgreSQL puts them ",
            )
            + t(
                "lên đầu với DESC); viết NULLS FIRST để đổi",
                "first with DESC); write NULLS FIRST to change it",
            )
        )
    if any(ties):
        notes.append(
            t(
                "các dòng ghi bằng nhau có giá trị như nhau ở mọi khóa sắp xếp, nên thứ tự giữa ",
                "rows marked tie have equal values in every sort key, so their order among ",
            )
            + t(
                "chúng không được đảm bảo; thêm một khóa sắp xếp nữa để cố định",
                "themselves is not guaranteed; add another sort key to fix it",
            )
        )
    return Step(
        "order",
        "ORDER BY " + ", ".join(o.sql("duckdb") for o in ordering),
        "",
        tail.names,
        rows.values,
        ["kept"] * len(rows.values),
        [None] * len(rows.values),
        [],
        [],
        {
            "previous_rows": rows.positions,
            "sort_columns": key_columns,
            "sort_desc": sort_desc,
            "sort_rank": sort_rank,
            "extra": [
                {"header": h, "values": v} for h, v in zip(extra_keys, rows.extra, strict=True)
            ],
            "ties": ties,
            "tie_groups": rows.tie_groups,
            "notes": notes,
        },
    )


def _limit_step(engine: Engine, select: exp.Select, previous: Step) -> Step:
    """The rows still in the query, in order, each skipped by OFFSET, kept, or past LIMIT."""
    run = _run_text(engine)
    limit_node, offset_node = select.args.get("limit"), select.args.get("offset")
    if limit_node is not None and limit_node.args.get("limit_options"):
        raise UnsupportedFeature("LIMIT PERCENT")

    def value(node: exp.Expression | None) -> int | None:
        # DuckDB evaluates the expression (LIMIT 1 + 1); Python only compares positions.
        return None if node is None else run(f"SELECT {node.expression.sql('duckdb')}")[1][0][0]

    limit, offset = value(limit_node), value(offset_node) or 0
    remaining = [i for i, st in enumerate(previous.row_status) if st != "removed"]
    statuses, reasons = [], []
    for p in range(1, len(remaining) + 1):
        if p <= offset:
            statuses.append("removed")
            reasons.append(t(f"bị OFFSET {offset} bỏ qua", f"skipped by OFFSET {offset}"))
        elif limit is None or p <= offset + limit:
            statuses.append("kept")
            reasons.append(t("được giữ", "kept"))
        else:
            statuses.append("removed")
            reasons.append(t(f"vượt quá LIMIT {limit}", f"beyond LIMIT {limit}"))

    notes: list[str] = []
    if previous.kind != "order":
        notes.append(
            t(
                "không có ORDER BY, nên những dòng nào được giữ không được đảm bảo và có thể đổi ",
                "there is no ORDER BY, so which rows are kept is not guaranteed and may change ",
            )
            + t("giữa các lần chạy", "between runs")
        )
    else:
        groups = [previous.detail["tie_groups"][i] for i in remaining]
        keys = previous.label.removeprefix("ORDER BY ")
        for cut, clause, verb in [
            (offset, "OFFSET", t("bỏ qua", "skips")),
            (None if limit is None else offset + limit, "LIMIT", t("giữ", "keeps")),
        ]:
            if cut and 0 < cut < len(groups) and groups[cut - 1] == groups[cut]:
                notes.append(
                    t(
                        f"dòng #{cut} và #{cut + 1} bằng nhau ở "
                        f"{keys}; {clause} {verb} một trong hai ",
                        f"rows #{cut} and #{cut + 1} tie on {keys}; {clause} {verb} one of them ",
                    )
                    + t("một cách tùy ý", "arbitrarily")
                )

    label = " ".join(
        part
        for part in (
            f"LIMIT {limit_node.expression.sql('duckdb')}" if limit_node else "",
            f"OFFSET {offset_node.expression.sql('duckdb')}" if offset_node else "",
        )
        if part
    )
    return Step(
        "limit",
        label,
        "",
        previous.columns,
        [previous.rows[i] for i in remaining],
        statuses,
        list(reasons),
        [],
        [],
        {"previous_rows": [i + 1 for i in remaining], "notes": notes},
    )


def _tail_steps(
    engine: Engine,
    select: exp.Select,
    previous: Step,
    row_id_exprs: list[exp.Expression],
    group_keys: list[exp.Expression] | None,
) -> list[Step]:
    """SELECT, then DISTINCT, ORDER BY and LIMIT / OFFSET when the query has them."""
    select_step = _select_step(engine, select, previous, row_id_exprs, group_keys)
    steps = [select_step]
    if select.args.get("distinct"):
        steps.append(_distinct_step(engine, select, select_step, row_id_exprs, group_keys))
    if select.args.get("order"):
        steps.append(_order_step(engine, select, row_id_exprs, group_keys))
    if select.args.get("limit") or select.args.get("offset"):
        steps.append(_limit_step(engine, select, steps[-1]))
    return steps


def _run_step(
    engine: Engine, kind: str, label: str, query: exp.Select, status: str, ordered: bool = False
) -> Step:
    """Run `query` with the hidden row id carried along (and in row-id order when `ordered`);
    show the user only `query` itself."""
    executed = query if _projects_rid(query) else query.select(exp.column(RID), append=True)
    if ordered:
        executed = executed.order_by(RID, copy=True)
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
        [],
        row_ids(columns, rows),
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
            right_rids = [r[0] for r in right.rids]
            match = match_groups(before.rids, right_rids, after.rids, status)
            colorable = match.pop("colorable")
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
                {
                    "join_type": spec.join_type,
                    "unmatched": unmatched,
                    # The joined table, shown beside "rows so far" (the previous step).
                    "right": {"columns": right.columns, "rows": right.rows, "rids": right_rids},
                    # Colour group per row of each input and of the result (None = no match).
                    "match": match,
                    "colorable": colorable,
                    # Columns compared by an equi-join, so their cells can carry the colour.
                    "key_columns": [
                        name
                        for k in spec.keys or []
                        for name in (
                            f"{k.left_alias}.{k.left_column}",
                            f"{k.right_alias}.{k.right_column}",
                        )
                    ],
                    "notes": []
                    if colorable
                    else [
                        t(
                            "mọi dòng ghép với mọi dòng, nên không có cặp khớp nào để tô màu",
                            "every row pairs with every row, so there are no matches to colour",
                        )
                    ],
                },
            )
        steps.append(step)
        before = after
    return steps


# ---------- WHERE ----------


def _where_projections(
    condition: exp.Expression, parts: list[exp.Expression], with_parts: bool
) -> list[exp.Expression]:
    projections: list[exp.Expression] = [exp.Paren(this=condition.copy()).as_("__where")]
    if with_parts:
        for i, part in enumerate(parts):
            projections.append(exp.Paren(this=part.copy()).as_(f"__part_{i}"))
            left = left_operand(part)
            if left is not None:
                projections.append(exp.Paren(this=left.copy()).as_(f"__part_{i}_l"))
            elif isinstance(part, _COMPARISONS):
                projections.append(exp.Paren(this=part.this.copy()).as_(f"__part_{i}_l"))
                projections.append(exp.Paren(this=part.expression.copy()).as_(f"__part_{i}_r"))
    return projections


def _where_values(
    columns: list[str], rows: list[tuple[Any, ...]], parts: list[exp.Expression], with_parts: bool
) -> WhereValues:
    named = [dict(zip(columns, row, strict=True)) for row in rows]
    results = [r["__where"] for r in named]
    if not with_parts:
        return WhereValues(results, None, None)
    part_values = [[r[f"__part_{i}"] for i in range(len(parts))] for r in named]
    operands = [
        [
            (r[f"__part_{i}_l"], None)
            if left_operand(p) is not None
            else (r[f"__part_{i}_l"], r[f"__part_{i}_r"])
            if isinstance(p, _COMPARISONS)
            else None
            for i, p in enumerate(parts)
        ]
        for r in named
    ]
    return WhereValues(results, part_values, operands)


def _where_step(
    engine: Engine,
    select: exp.Select,
    base: exp.Select,
    source_columns: list[str],
    source_names: list[str],
    owner_of: Callable[[exp.Column], str | None] = lambda _: None,
    clause: str = "WHERE",
) -> Step:
    """Every row of the previous step, with the WHERE (or HAVING, over groups) condition
    evaluated but not applied."""
    original = select.args[clause.lower()].this
    condition, notes = expand_aliases(original, select, {c.lower() for c in source_columns})
    combinator, parts = split_parts(condition)
    # Show and explain the parts as the user wrote them; evaluate the alias-expanded ones.
    _, written_parts = split_parts(original)

    # Evaluating the condition as columns can fail where filtering does not, because a
    # filter may skip the failing branch (x = 0 OR CAST(s AS INTEGER) = 1). Fall back step
    # by step: parts + whole → whole only → which rows the real WHERE keeps.
    exact = True
    try:
        query = base.select(*_where_projections(condition, parts, True), append=True, copy=True)
        columns, rows = _fetch(engine, query)
        values = _where_values(columns, rows, parts, True)
    except duckdb.Error:
        try:
            query = base.select(
                *_where_projections(condition, parts, False), append=True, copy=True
            )
            columns, rows = _fetch(engine, query)
            values = _where_values(columns, rows, parts, False)
        except duckdb.Error:
            exact = False
            query = base
            columns, rows = _fetch(engine, base)
            add = {"WHERE": base.where, "HAVING": base.having, "QUALIFY": base.qualify}[clause]
            filtered = add(original.copy(), copy=True)
            _, kept_rows = _fetch(engine, filtered)
            kept = {tuple(r) for r in row_ids(columns, kept_rows)}
            results = [True if tuple(r) in kept else None for r in row_ids(columns, rows)]
            values = WhereValues(results, None, None)

    table = strip_rid(columns, rows)
    rids = row_ids(columns, rows)
    padded = (
        [{name for name, rid in zip(source_names, r, strict=True) if rid is None} for r in rids]
        if source_names
        else [set() for _ in rows]
    )
    reasons = explain_where(combinator, written_parts, values, exact, padded, owner_of)
    in_subquery = _in_subquery(parts, values, combinator == "NOT")
    return Step(
        clause.lower(),
        f"{clause} {original.sql('duckdb')}",
        query.sql("duckdb"),
        table["columns"],
        table["rows"],
        ["kept" if r is True else "removed" for r in values.results],
        list(reasons),
        source_names,
        rids,
        {
            "parts": [p.sql("duckdb") for p in written_parts],
            "combinator": combinator,
            "part_values": values.part_values,
            "results": values.results,
            # False when only "kept or not" is known: removed rows were FALSE or NULL.
            "exact": exact,
            "notes": notes,
            **({"in_subquery": in_subquery} if in_subquery else {}),
        },
    )


def _in_subquery(
    parts: list[exp.Expression], values: WhereValues, negated_whole: bool
) -> dict[str, Any] | None:
    """For a diagram (spec 024): the first part `x [NOT] IN (subquery)` over a non-correlated
    subquery: the subquery's values and each row's value of x, as DuckDB computed them."""
    if values.operands is None:
        return None
    for i, part in enumerate(parts):
        inner = part.this if isinstance(part, exp.Not) else part
        if not isinstance(inner, exp.In) or inner.args.get("query") is None:
            continue
        returned = own_result(inner.args["query"])
        if not returned or returned.get("kind") != "list" or returned.get("per_row"):
            continue
        return {
            "part": i,
            "subquery": returned["label"],
            # NOT IN is split as NOT over one part, or kept as a NOT inside a part.
            "negated": isinstance(part, exp.Not) or negated_whole,
            "values": returned["values"],
            "has_null": returned["has_null"],
            "left": [row[i][0] if row[i] is not None else None for row in values.operands],
        }
    return None


def _owner_of(sources: list[Source]) -> Callable[[exp.Column], str | None]:
    """The alias a column reference belongs to (qualified, or unique by name)."""

    def owner(column: exp.Column) -> str | None:
        if column.table:
            return column.table
        name = column.name.lower()
        owners = [s.alias for s in sources if name in (c.lower() for c in s.columns)]
        return owners[0] if len(owners) == 1 else None

    return owner


# ---------- Window functions ----------


def _window_step(
    engine: Engine,
    group: WindowGroup,
    base: exp.Select,
    rid: exp.Expression,
    source_names: list[str],
) -> Step:
    """The rows so far, by partition and in the window's order, with one new column per
    function over this window; every row stays (6 rows in, 6 rows out)."""
    hidden = group_projections(group, rid.sql("duckdb"))
    query = base.select(
        *(exp.maybe_parse(sql, dialect="duckdb").as_(name) for name, sql in hidden.items()),
        append=True,
        copy=True,
    )
    query.set("order", None)
    query = query.order_by("__part", "__in_part")
    columns, rows = _fetch(engine, query)
    named = [dict(zip(columns, row, strict=True)) for row in rows]
    table = strip_rid(columns, rows)
    rids = row_ids(columns, rows)
    index = {tuple(r): i for i, r in enumerate(rids)}

    def row_of(member: Any) -> int:
        return index[tuple(member) if isinstance(member, list) else (member,)]

    frames = (
        [[row_of(m) for m in (r["__frame"] or [])] for r in named] if "__frame" in columns else None
    )
    fns = group.functions
    explanations: list[list[str]] = [[] for _ in rows]  # per row, one line per function
    plain: list[str] = []  # the only function's text, unprefixed, when there is just one
    notes: list[str] = []
    for j, fn in enumerate(fns):
        texts, fn_notes = explain_window(fn, function_view(named, j), frames, row_of)
        plain = texts
        for i, text in enumerate(texts):
            explanations[i].append(with_name(fn, text))
        notes += [n for n in fn_notes if n not in notes]
    framed = [fn for fn in fns if uses_frame(fn)]
    if framed:
        notes += [frame_text(fn) for fn in fns if not uses_frame(fn)]

    first = fns[0]
    partitions: list[dict[str, Any]] = []
    for i, r in enumerate(named):
        if not partitions or partitions[-1]["part"] != r["__part"]:
            label = ", ".join(
                f"{p.sql('duckdb')} = {sql_literal(r[f'__pk_{k}'])}"
                for k, p in enumerate(first.partition)
            )
            partitions.append(
                {"part": r["__part"], "label": label or t("mọi dòng", "all rows"), "rows": []}
            )
        partitions[-1]["rows"].append(i)
    source_columns = table["columns"]
    partition_columns = sorted(
        {source_columns.index(c) for p in first.partition for c in columns_read(p, source_columns)}
    )
    reasons = plain if len(fns) == 1 else ["; ".join(lines) for lines in explanations]
    return Step(
        "window",
        group.label,
        "",
        [*source_columns, *(fn.func.sql("duckdb") for fn in fns)],
        [
            [*values, *(r[f"__val_{j}"] for j in range(len(fns)))]
            for values, r in zip(table["rows"], named, strict=True)
        ],
        ["kept"] * len(rows),
        list(reasons),
        source_names,
        rids,
        {
            "result_columns": list(range(len(source_columns), len(source_columns) + len(fns))),
            "partition_columns": partition_columns,
            "partitions": [{"label": p["label"], "rows": p["rows"]} for p in partitions],
            "frames": frames,
            "frame_text": frame_text(framed[0] if framed else first),
            "ties": [bool(first.order) and r["__peers"] > 1 for r in named],
            "explanations": explanations,
            "functions": [fn.label for fn in fns],
            "uses": [fn.uses for fn in fns],
            "notes": notes,
        },
    )


# ---------- GROUP BY ----------


def _group_query(
    select: exp.Select,
    grouping: GroupingSpec,
    rid: exp.Expression,
    condition: exp.Expression | None,
) -> exp.Select:
    """One row per group: keys, aggregates, member row ids and each aggregate's inputs."""
    rid_sql = rid.sql("duckdb")
    projections: list[exp.Expression] = [
        k.copy().as_(k.sql("duckdb"), quoted=True) for k in grouping.keys
    ]
    projections += [a.copy().as_(a.sql("duckdb"), quoted=True) for a in grouping.aggregates]
    projections.append(
        sqlglot.parse_one(f"LIST({rid_sql} ORDER BY {rid_sql})", read="duckdb").as_("__members")
    )
    for j, agg in enumerate(grouping.aggregates):
        # Per member row: the value it passes in (1 for COUNT(*)) and, with FILTER, whether it
        # passed the filter, so each row can show what it contributed.
        arg = aggregate_argument(agg)
        value_sql = arg.sql("duckdb") if arg is not None else "1"
        projections.append(
            sqlglot.parse_one(f"LIST({value_sql} ORDER BY {rid_sql})", read="duckdb").as_(
                f"__in_{j}"
            )
        )
        if isinstance(agg, exp.Filter):
            condition_sql = agg.expression.this.sql("duckdb")
            projections.append(
                sqlglot.parse_one(f"LIST(({condition_sql}) ORDER BY {rid_sql})", read="duckdb").as_(
                    f"__pass_{j}"
                )
            )

    query = exp.select(*projections).from_(select.args["from_"].this.copy())
    for join in select.args.get("joins") or []:
        query = query.join(join.copy())
    if condition is not None:
        query = query.where(condition.copy())
    if grouping.keys:
        query = query.group_by(*(k.copy() for k in grouping.keys))
        query = query.order_by(*(f"{i + 1} NULLS LAST" for i in range(len(grouping.keys))))
    return query


def _group_step(
    engine: Engine,
    select: exp.Select,
    grouping: GroupingSpec,
    previous: Step,
    rid: exp.Expression,
    condition: exp.Expression | None,
) -> Step:
    query = _group_query(select, grouping, rid, condition)
    columns, rows = _fetch(engine, query)
    named = [dict(zip(columns, row, strict=True)) for row in rows]
    table = strip_rid(columns, rows)

    row_of = {tuple(src): i for i, src in enumerate(previous.sources)}
    members = [
        [
            {"row": row_of[key] + 1, "values": previous.rows[row_of[key]]}
            for key in (tuple(m) if isinstance(m, list) else (m,) for m in g["__members"] or [])
        ]
        for g in named
    ]
    inputs = [[g.get(f"__in_{j}") or [] for j in range(len(grouping.aggregates))] for g in named]
    passed = [
        [
            (g.get(f"__pass_{j}") or []) if isinstance(agg, exp.Filter) else None
            for j, agg in enumerate(grouping.aggregates)
        ]
        for g in named
    ]

    def counted(i: int, j: int) -> list[Any]:
        """The inputs the aggregate actually used: those that passed FILTER, if any."""
        ok = passed[i][j]
        return (
            inputs[i][j]
            if ok is None
            else [v for v, p in zip(inputs[i][j], ok, strict=True) if p is True]
        )

    key_count = len(grouping.keys)
    calculations = [
        [
            calculation(agg, row[key_count + j], counted(i, j), len(members[i]))
            for j, agg in enumerate(grouping.aggregates)
        ]
        for i, row in enumerate(table["rows"])
    ]
    notes = group_notes(grouping, table["rows"], len(rows) == 0 or not any(members))
    return Step(
        "group",
        grouping.label,
        query.sql("duckdb"),
        table["columns"],
        table["rows"],
        ["added"] * len(rows),
        [None] * len(rows),
        [],
        [],
        {
            "keys": [k.sql("duckdb") for k in grouping.keys],
            "aggregates": [a.sql("duckdb") for a in grouping.aggregates],
            "members": members,
            "member_columns": previous.columns,
            "calculations": calculations,
            # Per group, per aggregate, per member row: the value passed in (1 for COUNT(*)),
            # and whether the row passed FILTER (None when the aggregate has no FILTER).
            "inputs": inputs,
            "passed": passed,
            # Where each aggregate is used: SELECT aliases or expressions, and "HAVING".
            "aggregate_uses": grouping.uses,
            # Member columns the keys and each aggregate read, for highlighting.
            "key_columns": [c for k in grouping.keys for c in columns_read(k, previous.columns)],
            "aggregate_columns": [
                columns_read(aggregate_argument(a), previous.columns) for a in grouping.aggregates
            ],
            "notes": notes,
        },
    )


_TAIL_CLAUSES = ["select", "distinct", "order", "limit"]
_TAIL_ARGS = {
    "select": [],
    "distinct": ["distinct"],
    "order": ["order"],
    "limit": ["limit", "offset"],
}


def _shown_sql(select: exp.Select, steps: list[Step]) -> None:
    """Replace each step's SQL with the part of the user's query it has run so far
    (`FROM a JOIN b ON …`), instead of the query we built to compute it."""
    query = exp.select("*").from_(select.args["from_"].this.copy())
    joins = list(select.args.get("joins") or [])
    joined = 0
    for step in steps:
        if step.scope is not None:
            continue  # A subquery's own steps (run once per row) keep their SQL.
        if step.kind == "join":
            query = query.join(joins[joined].copy())
            joined += 1
        elif step.kind in ("where", "group", "having", "qualify"):
            node = select.args.get(step.kind)
            if node is not None:
                query.set(step.kind, node.copy())
        if step.kind == "window":
            step.sql = ""  # the label already shows the window; columns show the functions
        elif step.kind in _TAIL_CLAUSES:
            # SELECT, then DISTINCT, ORDER BY and LIMIT/OFFSET join one at a time.
            shown = select.copy()
            for later in _TAIL_CLAUSES[_TAIL_CLAUSES.index(step.kind) + 1 :]:
                for arg in _TAIL_ARGS[later]:
                    shown.set(arg, None)
            step.sql = shown.sql("duckdb")
        else:
            step.sql = query.sql("duckdb").removeprefix("SELECT * ")


def build_steps(
    engine: Engine,
    sql: str,
    outer_rows: dict[int, int] | None = None,
    rounds: dict[str, int] | None = None,
) -> list[Step]:
    """The steps of `sql`. `outer_rows` chooses, per correlated subquery number, the outer
    row whose own steps are shown (spec 010; the first row by default)."""
    # Subqueries and the parts of set operations are numbered in reading order across the
    # whole request (specs 009, 011).
    # Choices of the user, threaded through every level: per correlated subquery its
    # outer row (spec 010), per recursive CTE its round (spec 021).
    choices = Choices(outer_rows or {}, {k.lower(): v for k, v in (rounds or {}).items()})
    # The SELECT-only rule on the tree first; then DuckDB, the reference, decides whether the
    # query is valid, so its error (not one about a derived query) is what the learner reads.
    _parse_query(sql)
    engine.validate(sql)
    steps = _build_query(engine, sql, (), itertools.count(1), choices, itertools.count(1))
    add_highlights(sql, steps)
    add_meanings(sql, steps, schema=schema_of(engine))
    return steps


def _build_query(
    engine: Engine,
    sql: str,
    path: Path,
    numbering: Iterator[int],
    choices: "Choices",
    query_numbering: Iterator[int],
) -> list[Step]:
    """The steps of `sql`, which sits at `path` in the user's tree; each step not placed
    by a deeper level gets that path (plus its own `_rel`, if it set one)."""

    def build(body: str, rel: Path = ()) -> list[Step]:
        return _build_query(engine, body, path + rel, numbering, choices, query_numbering)

    steps = _route(engine, sql, build, numbering, choices, query_numbering)
    for step in steps:
        if getattr(step, "_path", None) is None:
            step._path = path + getattr(step, "_rel", ())
    return steps


def _route(
    engine: Engine,
    sql: str,
    build: Callable[..., list[Step]],
    numbering: Iterator[int],
    choices: "Choices",
    query_numbering: Iterator[int],
) -> list[Step]:
    select = _parse_query(sql)
    if select.args.get("with_"):
        # Each CTE is built by this same function on its own body (spec 008).
        return build_cte_steps(engine, select, build, choices.rounds, Step)
    if isinstance(select, exp.SetOperation):
        return build_setop_steps(engine, select, build, query_numbering, _run_text(engine), Step)
    if has_values(select):
        # A VALUES list is kept as a table with row ids first.
        return build_values_steps(engine, select, build)
    if has_subqueries(select):
        return build_subquery_steps(engine, select, build, numbering, choices.outer_rows)
    if not select.args.get("from_"):
        return [_no_from_step(engine, select)]
    steps = _build_steps(engine, sql)
    _shown_sql(select, steps)
    return steps


def _no_from_step(engine: Engine, select: exp.Select) -> Step:
    """SELECT without FROM (e.g. `SELECT 1`): no table to step through, one SELECT step
    with DuckDB's result."""
    sql = select.sql("duckdb")
    columns, rows = _run_text(engine)(sql)
    return Step(
        "select",
        "SELECT " + ", ".join(columns),
        sql,
        columns,
        [list(r) for r in rows],
        ["kept"] * len(rows),
        [None] * len(rows),
        [],
        [],
        {
            "notes": [
                t(
                    "không có FROM, nên danh sách SELECT được tính một lần, không đọc dòng nào",
                    "there is no FROM, so the SELECT list is computed once, with no rows read",
                )
            ]
        },
    )


def _build_steps(engine: Engine, sql: str) -> list[Step]:
    select = _parse_select(sql)
    where = select.args.get("where")
    having = select.args.get("having")
    if where:
        check_supported(where.this)
    if having:
        check_supported(having.this, "HAVING")
    qualify = select.args.get("qualify")
    if qualify:
        check_supported(qualify.this, "QUALIFY")

    joins_ast = select.args.get("joins")
    if joins_ast:
        first, joins = parse_sources(select, engine.columns_of)
        sources = [first, *(j.source for j in joins)]
        steps = _run_join_queries(engine, select, first, joins)
        source_columns = [c for s in sources for c in s.columns]
        if where:
            base = _so_far(select, sources, len(joins))
            steps += _per_row(engine, base, where.this)
            steps.append(
                _where_step(
                    engine,
                    select,
                    base,
                    source_columns,
                    [s.alias for s in sources],
                    _owner_of(sources),
                )
            )
        rid: exp.Expression = exp.Array(
            expressions=[exp.column(RID, table=s.alias, quoted=True) for s in sources]
        )
    else:
        # Single table: DuckDB reads FROM as written (and blocks table functions on files).
        source = select.args["from_"].this
        from_query = exp.select("*").from_(source.copy())
        steps = [
            _run_step(
                engine, "from", f"FROM {source.sql('duckdb')}", from_query, "added", ordered=True
            )
        ]
        columns, _ = engine.run(from_query.limit(0).sql("duckdb"))
        source_columns = [c for c in columns if not is_hidden(c)]
        if where:
            base = exp.select("*").from_(source.copy()).order_by(RID)
            steps += _per_row(engine, base, where.this)
            steps.append(_where_step(engine, select, base, source_columns, []))
        rid = exp.column(RID)

    row_id_exprs = (
        [exp.column(RID, table=s.alias, quoted=True) for s in sources]
        if joins_ast
        else [exp.column(RID)]
    )
    grouping = parse_grouping(select, {c.lower() for c in source_columns})
    windows = find_windows(select)  # also rejects window forms we cannot show
    if grouping is None:
        # "Rows so far" after WHERE, the input of window functions, QUALIFY and SELECT.
        base = (
            _so_far(select, sources, len(joins))
            if joins_ast
            else exp.select("*").from_(select.args["from_"].this.copy()).order_by(RID)
        )
        if where:
            lowered = {c.lower() for c in source_columns}
            base = base.where(expand_aliases(where.this, select, lowered)[0])
        if windows or qualify:
            names = [s.alias for s in sources] if joins_ast else []
            for group in group_windows(windows):
                steps.append(_window_step(engine, group, base, rid, names))
            if qualify:
                owner = _owner_of(sources) if joins_ast else (lambda _: None)
                steps.append(
                    _where_step(
                        engine, select, base, source_columns, names, owner, clause="QUALIFY"
                    )
                )
        steps += _per_row(engine, base, *select.expressions)
        steps += _tail_steps(engine, select, _last_main(steps), row_id_exprs, None)
        return steps

    if qualify:
        raise UnsupportedFeature("QUALIFY with GROUP BY")
    condition = None
    if where:
        condition, _ = expand_aliases(where.this, select, {c.lower() for c in source_columns})
    steps.append(_group_step(engine, select, grouping, steps[-1], rid, condition))
    base = _group_query(select, grouping, rid, condition)
    if having:
        steps += _per_row(engine, base, having.this)
        steps.append(_where_step(engine, select, base, source_columns, [], clause="HAVING"))
        base = base.having(having.this.copy())
    steps += _per_row(engine, base, *select.expressions)
    steps += _tail_steps(engine, select, _last_main(steps), row_id_exprs, grouping.keys)
    return steps


def _per_row(engine: Engine, base: exp.Select, *nodes: exp.Expression) -> list[Step]:
    """For each correlated subquery in `nodes` (spec 010): its answers for every row of
    `base`, then its own steps for the chosen row."""
    steps: list[Step] = []
    for entry in correlated_in(*nodes):
        steps += per_row_steps(engine, entry, base, lambda q: _fetch(engine, q), Step)
    return steps


def _last_main(steps: list[Step]) -> Step:
    """The last step of this query itself, not of a subquery shown before a clause."""
    return next(s for s in reversed(steps) if s.scope is None)
