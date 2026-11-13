"""Check a practice answer against the exercise's reference query (spec 040).

Both queries pass the same SELECT-only rule as the steps, and DuckDB does the comparing
(ADR 0001): the rows one query has and the other lacks come from EXCEPT ALL both ways.
"""

from dataclasses import dataclass
from typing import Any

from sqlglot import exp

from sqlstepper.engine import Engine, is_hidden
from sqlstepper.errors import StepError
from sqlstepper.steps import parse_query

SAMPLE_ROWS = 3


class BadReference(StepError):
    """The exercise's own query is broken: a content bug, not the learner's."""

    kind = "reference"


@dataclass
class RowDiff:
    count: int
    rows: list[list[Any]]


@dataclass
class CheckResult:
    correct: bool
    columns: dict[str, list[str]]
    # None when the column counts differ, so rows cannot be compared.
    missing: RowDiff | None
    extra: RowDiff | None
    # None unless the exercise asks for an order.
    order_ok: bool | None
    expected_rows: int
    got_rows: int


@dataclass
class _Shape:
    query: exp.Query
    names: list[str]
    # Positions of the columns the user sees (hidden row ids are left out).
    visible: list[int]

    @property
    def visible_names(self) -> list[str]:
        return [self.names[i] for i in self.visible]


def _shape(engine: Engine, query: exp.Query) -> _Shape:
    probe = exp.select("*").from_(query.subquery("q")).limit(0)
    names, _ = engine.run(probe.sql(dialect="duckdb"))
    return _Shape(query, names, [i for i, name in enumerate(names) if not is_hidden(name)])


def _visible(shape: _Shape) -> exp.Select:
    """The query's visible columns, renamed by position so equal names never clash."""
    alias = exp.TableAlias(
        this=exp.to_identifier("q"),
        columns=[exp.to_identifier(f"c{i}") for i in range(len(shape.names))],
    )
    columns = [exp.column(f"c{i}", table="q") for i in shape.visible]
    return exp.select(*columns).from_(exp.Subquery(this=shape.query.copy(), alias=alias))


def _difference(engine: Engine, left: exp.Select, right: exp.Select) -> RowDiff:
    rows = exp.Except(this=left.copy(), expression=right.copy(), distinct=False)
    counted = exp.select(exp.func("count", exp.Star())).from_(rows.subquery("d"))
    _, ((count,),) = engine.run(counted.sql(dialect="duckdb"))
    sample = exp.select("*").from_(rows.subquery("d")).limit(SAMPLE_ROWS)
    _, found = engine.run(sample.sql(dialect="duckdb"))
    return RowDiff(count=count, rows=[list(row) for row in found])


def _rows(engine: Engine, select: exp.Select) -> list[tuple[Any, ...]]:
    return engine.run(select.sql(dialect="duckdb"))[1]


def _column_values(engine: Engine, select: exp.Select, count: int) -> list[str]:
    """Each column's values, sorted, as DuckDB writes them: a column's fingerprint."""
    renamed = exp.select(
        *[exp.column(name, table="w").as_(f"c{i}") for i, name in enumerate(select.named_selects)]
    ).from_(select.subquery("w"))
    sized = exp.select(
        *[
            exp.func(
                "list_sort",
                exp.func("list", exp.cast(exp.column(f"c{i}", table="v"), "VARCHAR")),
            ).as_(f"f{i}")
            for i in range(count)
        ]
    ).from_(renamed.subquery("v"))
    _, ((*values,),) = engine.run(sized.sql(dialect="duckdb"))
    return [str(v) for v in values]


def _matching(engine, want, have, wanted_names, got_names, count) -> list[int] | None:
    """For each expected column, the learner's column holding the same values (its name
    breaking ties), or None when no such matching exists (2026-11-05)."""
    a = _column_values(engine, want, count)
    b = _column_values(engine, have, count)
    free = list(range(count))
    out = []
    for i in range(count):
        same = [j for j in free if b[j] == a[i]]
        if not same:
            return None
        named = [j for j in same if got_names[j].casefold() == wanted_names[i].casefold()]
        pick = named[0] if named else (i if i in same else same[0])
        out.append(pick)
        free.remove(pick)
    return out


def check_answer(
    engine: Engine, sql: str, reference: str, ordered: bool, names: list[str] | None = None
) -> CheckResult:
    """`names`: the column names the exercise asks for; None means all of them, as written.
    Columns may come in any order: each is matched to the expected one with the same values,
    and DuckDB compares the rows of the columns so lined up."""
    try:
        expected = _shape(engine, parse_query(reference))
    except Exception as e:  # noqa: BLE001 - any failure of the reference is a content bug
        raise BadReference(f"The exercise's reference query fails: {e}") from e
    got = _shape(engine, parse_query(sql))

    want, have = _visible(expected), _visible(got)
    expected_rows = _rows(engine, want)
    got_rows = _rows(engine, have)
    columns = {"expected": expected.visible_names, "got": got.visible_names}

    if len(expected.visible) != len(got.visible):
        return CheckResult(False, columns, None, None, None, len(expected_rows), len(got_rows))

    count = len(expected.visible)
    lined = _matching(engine, want, have, expected.visible_names, got.visible_names, count)
    if lined is not None and lined != list(range(count)):
        have = exp.select(*[have.expressions[j].copy() for j in lined]).from_(
            have.args["from_"].copy()
        )
        got_rows = _rows(engine, have)
        ordered_names = [got.visible_names[j] for j in lined]
    else:
        ordered_names = got.visible_names
    wanted = expected.visible_names if names is None else names
    asked = {n.casefold() for n in wanted}
    same_names = all(
        g.casefold() == w.casefold()
        for g, w in zip(ordered_names, expected.visible_names, strict=True)
        if w.casefold() in asked
    )

    missing = _difference(engine, want, have)
    extra = _difference(engine, have, want)
    same_rows = missing.count == 0 and extra.count == 0
    # Both row lists are DuckDB's own results in its output order; comparing them in turn
    # only says whether the order matches, it computes nothing.
    order_ok = (same_rows and expected_rows == got_rows) if ordered else None
    correct = same_names and same_rows and order_ok is not False
    return CheckResult(
        correct, columns, missing, extra, order_ok, len(expected_rows), len(got_rows)
    )
