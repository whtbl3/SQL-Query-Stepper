"""Correlated subqueries (spec 010): a subquery that reads the outer row, once per row.

DuckDB computes every answer: the base of the clause that uses the subquery (the rows so
far at that point) gets the outer values and the subquery's answer as extra columns, with
the correlation intact (ADR 0001). For one chosen outer row, the subquery is then built
with that row's values in place of the outer columns, so its own steps can be shown.
"""

import datetime
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

import duckdb
import sqlglot
from sqlglot import exp

from sqlstepper.astutil import SUBQUERY_NODES
from sqlstepper.engine import Engine, is_hidden
from sqlstepper.errors import StepError
from sqlstepper.joins import sql_literal

from .i18n import t

# Distinct combinations of outer values a correlated subquery may run for (spec decision 3).
MAX_INPUTS = 200


@dataclass
class Correlated:
    label: str  # "subquery 1"
    scope: str  # "subquery 1 (WHERE)"
    kind: str  # scalar, list, exists, any, all
    clause: str
    body: exp.Select
    outer_refs: list[exp.Column]
    build: Callable[..., list[Any]]
    # Paths (spec 012), from the query using it: the body, and the subquery itself.
    body_path: tuple = ()
    holder_path: tuple = ()
    chosen: int = 0
    # Per row of the clause's base: the subquery's answer (a value, a list, a row count).
    answers: list[Any] = field(default_factory=list)


# Registered correlated subqueries, by their body's SQL, while their query is built.
REGISTRY: dict[str, Correlated] = {}


def registered(node: exp.Expression) -> Correlated | None:
    select = node if isinstance(node, exp.Select) else node.this
    return REGISTRY.get(select.sql("duckdb")) if isinstance(select, exp.Select) else None


def _body_columns(body: exp.Select):
    """Columns of the body itself, not of subqueries nested in it."""
    for n in body.walk(prune=lambda n: n is not body and isinstance(n, SUBQUERY_NODES)):
        if isinstance(n, exp.Column):
            yield n


def outer_refs(engine: Engine, body: exp.Select) -> list[exp.Column]:
    """Columns the body reads from the outer row: a qualifier that is not one of its own
    sources, or an unqualified name none of its sources has."""
    holders = [body.args.get("from_"), *(body.args.get("joins") or [])]
    sources = [h.this for h in holders if h is not None]
    aliases = {s.alias_or_name.lower() for s in sources}
    names: set[str] = {e.alias.lower() for e in body.expressions if e.alias}
    for source in sources:
        try:
            described = engine.con.execute(
                f"DESCRIBE SELECT * FROM {source.sql('duckdb')}"
            ).fetchall()
        except duckdb.Error as e:
            raise StepError(
                t(
                    f"chưa hỗ trợ truy vấn con tương quan trong FROM ({e})",
                    f"correlated subquery in FROM is not supported yet ({e})",
                )
            ) from e
        names |= {d[0].lower() for d in described}
    refs: dict[str, exp.Column] = {}
    for column in _body_columns(body):
        outer = (
            column.table.lower() not in aliases
            if column.table
            else column.name.lower() not in names
        )
        if outer:
            refs.setdefault(_key(column), column)
    return list(refs.values())


def _key(column: exp.Column) -> tuple[str, str]:
    return (column.table.lower(), column.name.lower())


def _ref_text(column: exp.Column) -> str:
    """`o.customer_id` as written, without any comment attached to it."""
    return exp.column(column.name, table=column.table or None).sql("duckdb")


def _literal(value: Any) -> exp.Expression:
    # A datetime is also a date: test it first.
    if isinstance(value, datetime.datetime):
        return sqlglot.parse_one(f"TIMESTAMP '{value.isoformat(sep=' ')}'", read="duckdb")
    if isinstance(value, datetime.date):
        return sqlglot.parse_one(f"DATE '{value.isoformat()}'", read="duckdb")
    return sqlglot.parse_one(sql_literal(value), read="duckdb")


def _substitute(body: exp.Select, refs: list[exp.Column], values: list[Any]) -> exp.Select:
    by_key = {_key(r): _literal(v) for r, v in zip(refs, values, strict=True)}

    def replace(n: exp.Expression) -> exp.Expression:
        if isinstance(n, exp.Column) and _key(n) in by_key:
            return by_key[_key(n)].copy()
        return n

    return body.copy().transform(replace)


def _answer_expression(entry: Correlated) -> exp.Expression:
    body_sql = entry.body.sql("duckdb")
    if entry.kind == "scalar":
        return exp.Subquery(this=entry.body.copy())
    if entry.kind == "exists":
        return sqlglot.parse_one(f"(SELECT COUNT(*) FROM ({body_sql}) AS __c)", read="duckdb")
    return sqlglot.parse_one(f"ARRAY({body_sql})", read="duckdb")


def per_row_steps(
    engine: Engine,
    entry: Correlated,
    base: exp.Select,
    fetch: Callable[[exp.Select], tuple[list[str], list[tuple[Any, ...]]]],
    make_step: Callable[..., Any],
) -> list[Any]:
    """The answers for every row of `base`, then the subquery's steps for the chosen row."""
    refs = [r.copy().as_(f"__val_out_{i}") for i, r in enumerate(entry.outer_refs)]
    ref_sql = [_ref_text(r) for r in entry.outer_refs]
    if entry.kind == "scalar":
        # One row at most per outer row; find the first outer row breaking it.
        count = sqlglot.parse_one(
            f"(SELECT COUNT(*) FROM ({entry.body.sql('duckdb')}) AS __c)", read="duckdb"
        )
        columns, rows = fetch(base.select(*refs, count.as_("__val_count"), append=True))
        at = columns.index("__val_count")
        for i, row in enumerate(rows):
            if row[at] > 1:
                outer = ", ".join(
                    f"{s} = {sql_literal(row[columns.index(f'__val_out_{k}')])}"
                    for k, s in enumerate(ref_sql)
                )
                raise StepError(
                    t(
                        f"{entry.label} trả về {row[at]} dòng với dòng ngoài #{i + 1} ({outer}), ",
                        f"{entry.label} returns {row[at]} rows for outer row #{i + 1} ({outer}), ",
                    )
                    + t(
                        "nhưng một giá trị chỉ được có một dòng (không dòng nào thì là NULL).",
                        "but a value needs one row (no row gives NULL).",
                    )
                )
    query = base.select(*refs, _answer_expression(entry).as_("__val_answer"), append=True)
    columns, rows = fetch(query)
    out_at = [columns.index(f"__val_out_{k}") for k in range(len(refs))]
    answer_at = columns.index("__val_answer")
    entry.answers = [row[answer_at] for row in rows]
    inputs = len({tuple(row[i] for i in out_at) for row in rows})
    if inputs > MAX_INPUTS:
        raise StepError(
            t(
                f"{entry.label} sẽ chạy với {inputs} giá trị ngoài khác nhau; ",
                f"{entry.label} would run for {inputs} different outer values; ",
            )
            + t(
                f"chỉ hiện được tối đa {MAX_INPUTS}. Hãy lọc bớt các dòng ngoài trước.",
                f"up to {MAX_INPUTS} can be shown. Filter the outer rows first.",
            )
        )

    visible = [i for i, c in enumerate(columns) if not is_hidden(c)]
    shown_columns = [columns[i] for i in visible]
    lowered = {c.lower(): c for c in shown_columns}
    outer_columns = []
    for r in entry.outer_refs:
        name = lowered.get(_ref_text(r).lower()) or lowered.get(r.name.lower())
        if name and name not in outer_columns:
            outer_columns.append(name)
    entry.chosen = min(entry.chosen, max(len(rows) - 1, 0))
    answers = make_step(
        "per_row",
        f"EACH ROW {entry.label}",
        query.sql("duckdb"),
        [*shown_columns, entry.label],
        [[*(row[i] for i in visible), row[answer_at]] for row in rows],
        ["added"] * len(rows),
        [None] * len(rows),
        [],
        [],
        {
            "subquery": entry.label,
            "answer_kind": entry.kind,
            "outer_refs": ref_sql,
            "outer_columns": outer_columns,
            "chosen": entry.chosen,
            "input_count": inputs,
            "notes": [
                t(
                    f"{entry.label} đọc {', '.join(ref_sql)} từ dòng ngoài, nên nó chạy "
                    f"một lần cho mỗi dòng ({inputs} đầu vào khác nhau)",
                    f"{entry.label} reads {', '.join(ref_sql)} from the outer row, so it runs "
                    f"once per row ({inputs} different inputs)",
                )
            ],
        },
    )
    answers.scope = entry.scope
    answers._rel = entry.holder_path
    if not rows:
        return [answers]

    chosen = rows[entry.chosen]
    values = [chosen[i] for i in out_at]
    own_steps = entry.build(
        _substitute(entry.body, entry.outer_refs, values).sql("duckdb"), entry.body_path
    )
    for step in own_steps:
        if step.scope is None:
            step.scope = entry.scope
    first = own_steps[0]
    notes = [
        t(
            f"{s} = {sql_literal(v)} lấy từ dòng ngoài #{entry.chosen + 1}",
            f"{s} = {sql_literal(v)} comes from outer row #{entry.chosen + 1}",
        )
        for s, v in zip(ref_sql, values, strict=True)
    ]
    first.detail = {
        **(first.detail or {}),
        "notes": [*notes, *((first.detail or {}).get("notes") or [])],
    }
    return [answers, *own_steps]


def correlated_in(*nodes: exp.Expression | None) -> list[Correlated]:
    """Registered correlated subqueries used in `nodes`, in reading order."""
    found: list[Correlated] = []
    for node in nodes:
        for select in node.find_all(exp.Select) if node is not None else []:
            entry = registered(select)
            if entry is not None and entry not in found:
                found.append(entry)
    return found
