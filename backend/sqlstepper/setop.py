"""Set operations (spec 011): UNION, INTERSECT and EXCEPT, with or without ALL.

Each query of the operation is built by the normal pipeline as its own group ("query k");
its kept rows go into a temp table with positional columns. Each operator then gets a
combine step listing both sides' rows. DuckDB computes, over both sides tagged with side
and position, every count the statuses need (copies per side, the first equal row), with
PARTITION BY over all columns, which treats NULLs as equal as set operations do (ADR
0001); Python only turns those counts into statuses and reasons.
"""

import itertools
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from typing import Any

from sqlglot import exp

from sqlstepper.cte import quote
from sqlstepper.engine import RID, Engine, is_hidden
from sqlstepper.errors import UnsupportedFeature
from sqlstepper.paths import Path, path_of

from .i18n import t

_counter = itertools.count()

Run = Callable[[str], tuple[list[str], list[tuple[Any, ...]]]]


@dataclass
class _Side:
    """Rows one side of an operator reads: a query's result or an earlier combine step's."""

    name: str
    internal: str
    names: list[str]
    count: int
    # The step holding these rows, which names who reads them.
    last: Any


def _operator(node: exp.SetOperation) -> str:
    return node.key.upper() + ("" if node.args.get("distinct") else " ALL")


def _columns(width: int) -> list[str]:
    return [f"__c{i}" for i in range(width)]


def _keep(engine: Engine, select_sql: str, created: list[str]) -> str:
    """A temp table of `select_sql`'s rows (`__rid` first, then `__c0`, `__c1`, …)."""
    internal = f"__set_{next(_counter)}"
    engine.con.execute(f"CREATE TEMP TABLE {quote(internal)} AS {select_sql}")
    created.append(internal)
    return internal


def _leaf(
    engine: Engine,
    node: exp.Select,
    name: str,
    build: Callable[..., list[Any]],
    created: list[str],
    rel: Path,
) -> tuple[_Side, list[Any]]:
    sql = node.sql("duckdb")
    steps = build(sql, rel)
    for step in steps:
        if step.scope is None:
            step.scope = name
    last = steps[-1]
    # The query's own types (and names), from DuckDB; our hidden row ids left out.
    described = [d for d in engine.con.execute(f"DESCRIBE {sql}").fetchall() if not is_hidden(d[0])]
    values = [
        list(row) for row, st in zip(last.rows, last.row_status, strict=True) if st != "removed"
    ]
    internal = f"__set_{next(_counter)}"
    definition = ", ".join(
        [
            f'"{RID}" BIGINT',
            *(f"{c} {d[1]}" for c, d in zip(_columns(len(described)), described, strict=True)),
        ]
    )
    engine.con.execute(f"CREATE TEMP TABLE {quote(internal)} ({definition})")
    created.append(internal)
    if values:
        placeholders = ", ".join("?" * (len(described) + 1))
        engine.con.executemany(
            f"INSERT INTO {quote(internal)} VALUES ({placeholders})",
            [[i + 1, *row] for i, row in enumerate(values)],
        )
    names = [d[0] for d in described]
    last.detail = {
        **(last.detail or {}),
        "cte_result": {
            "name": name,
            "kind": "query",
            "columns": names,
            "rows": len(values),
            "notes": [],
            "read_by": [],
        },
    }
    return _Side(name, internal, names, len(values), last), steps


@dataclass
class _Counts:
    side: int
    pos: int
    values: list[Any]
    copy: int
    left_n: int
    right_n: int
    first: int
    left_first: int | None
    right_first: int | None


def _counts(run: Run, left: _Side, right: _Side) -> list[_Counts]:
    width = len(left.names)
    cols = ", ".join(_columns(width))
    both = (
        f'SELECT 0 AS __side, "{RID}" AS __pos, {cols} FROM {quote(left.internal)} '
        f'UNION ALL SELECT 1, "{RID}", {cols} FROM {quote(right.internal)}'
    )
    every = f"PARTITION BY {cols}"
    sql = (
        f"SELECT __side, __pos, {cols}, "
        f"row_number() OVER (PARTITION BY __side, {cols} ORDER BY __pos), "
        f"count(*) FILTER (WHERE __side = 0) OVER ({every}), "
        f"count(*) FILTER (WHERE __side = 1) OVER ({every}), "
        f"first_value(__side * {left.count} + __pos) OVER ({every} ORDER BY __side, __pos), "
        f"min(__pos) FILTER (WHERE __side = 0) OVER ({every}), "
        f"min(__pos) FILTER (WHERE __side = 1) OVER ({every}) "
        f"FROM ({both}) ORDER BY __side, __pos"
    )
    _, rows = run(sql)
    return [
        _Counts(r[0], r[1], list(r[2 : 2 + width]), *r[2 + width :])  # type: ignore[arg-type]
        for r in rows
    ]


def _statuses(
    operator: str, rows: list[_Counts], left: _Side, right: _Side
) -> tuple[list[str], list[str | None]]:
    """Kept or removed, and why, for every row of both sides (left rows first)."""

    def at(side: int, pos: int | None) -> int:
        # Row numbers of the combine step: the left side's rows come first.
        return (pos or 0) + (left.count if side else 0)

    statuses: list[str] = []
    reasons: list[str | None] = []
    for r in rows:
        if operator == "UNION ALL":
            status, reason = "kept", None
        elif operator == "UNION":
            first_row = r.first
            if first_row == at(r.side, r.pos):
                status, reason = "kept", None
            else:
                status, reason = (
                    "removed",
                    t(f"giống dòng #{first_row}", f"same as row #{first_row}"),
                )
        elif r.side == 1:
            status, reason = "removed", _right_reason(operator, r, at, left)
        elif operator in ("INTERSECT", "EXCEPT"):
            if r.copy > 1:
                status, reason = (
                    "removed",
                    t(f"giống dòng #{at(0, r.left_first)}", f"same as row #{at(0, r.left_first)}"),
                )
            elif (r.right_n > 0) == (operator == "INTERSECT"):
                status = "kept"
                reason = (
                    t(
                        f"{right.name} cũng có dòng này (dòng #{at(1, r.right_first)})",
                        f"{right.name} has it too (row #{at(1, r.right_first)})",
                    )
                    if r.right_n
                    else t(f"{right.name} không có dòng nào bằng", f"{right.name} has no equal row")
                )
            else:
                status = "removed"
                reason = (
                    t(
                        f"{right.name} có một dòng bằng (#{at(1, r.right_first)})",
                        f"{right.name} has an equal row (#{at(1, r.right_first)})",
                    )
                    if r.right_n
                    else t(f"{right.name} không có dòng nào bằng", f"{right.name} has no equal row")
                )
        else:
            keep = r.copy <= r.right_n if operator == "INTERSECT ALL" else r.copy > r.right_n
            status = "kept" if keep else "removed"
            word = "được giữ" if keep else "bị loại"
            has = t(
                f"bản {r.copy}/{r.left_n} ở bên trái", f"copy {r.copy} of {r.left_n} on the left"
            )
            if operator == "INTERSECT ALL":
                reason = t(
                    f"{has}; {right.name} có {_copies(r.right_n)}, nên nó {word}",
                    f"{has}; {right.name} has {_copies(r.right_n)}, so it is {status}",
                )
            else:
                reason = t(
                    f"{has}; {right.name} bớt {_copies(r.right_n)}, nên nó {word}",
                    f"{has}; {right.name} removes {_copies(r.right_n)}, so it is {status}",
                )
        statuses.append(status)
        reasons.append(reason)
    return statuses, reasons


def _copies(n: int) -> str:
    return t(f"{n} bản", "1 copy" if n == 1 else f"{n} copies")


def _right_reason(operator: str, r: _Counts, at: Callable[..., int], left: _Side) -> str:
    """Rows of the right side of INTERSECT / EXCEPT are only compared, never returned."""
    if r.left_n == 0:
        return t(f"{left.name} không có dòng nào bằng", f"{left.name} has no equal row") + (
            ""
            if operator.startswith("INTERSECT")
            else t(", nên không bớt gì", ", so it removes nothing")
        )
    first = at(0, r.left_first)
    if operator == "INTERSECT":
        return t(
            f"bằng dòng #{first}; INTERSECT trả về dòng của bên trái",
            f"equal to row #{first}; INTERSECT returns the left side's row",
        )
    if operator == "EXCEPT":
        return t(
            f"bớt dòng #{first} (và các bản của nó) khỏi {left.name}",
            f"removes row #{first} (and its copies) from {left.name}",
        )
    if operator == "INTERSECT ALL":
        return t(
            f"chỉ để đếm: {left.name} giữ số bản bằng số bản có ở cả hai bên",
            f"only counted: {left.name} keeps as many copies as both sides have",
        )
    if r.copy <= r.left_n:
        return t(
            f"bớt một bản của dòng #{first} khỏi {left.name}",
            f"removes one copy of row #{first} from {left.name}",
        )
    return t(
        f"{left.name} không còn bản nào của dòng #{first} để bớt",
        f"no copy of row #{first} is left in {left.name} to remove",
    )


def _notes(
    operator: str,
    rows: list[_Counts],
    statuses: list[str],
    left: _Side,
    right: _Side,
) -> list[str]:
    notes: list[str] = []
    if operator == "UNION ALL":
        notes.append(
            t(
                "UNION ALL giữ mọi dòng của hai bên, kể cả dòng trùng",
                "UNION ALL keeps every row of both sides, duplicates included",
            )
        )
    if any(None in r.values and r.left_n + r.right_n > 1 for r in rows):
        notes.append(
            t(
                "phép tập hợp coi các NULL là bằng nhau, nên các dòng chỉ khác nhau ở NULL được ",
                "set operations treat NULLs as equal, so rows that differ only in NULLs count as ",
            )
            + t(
                "tính là cùng một dòng (khác với WHERE, nơi NULL = NULL không phải TRUE)",
                "the same row (unlike WHERE, where NULL = NULL is not TRUE)",
            )
        )
    if [n.lower() for n in left.names] != [n.lower() for n in right.names]:
        pairs = ", ".join(
            f"{a} ↔ {b}" for a, b in zip(left.names, right.names, strict=True) if a != b
        )
        notes.append(
            t(
                f"các cột được ghép theo vị trí, không theo tên ({pairs}); kết quả giữ tên cột ",
                f"columns are matched by position, not by name ({pairs}); the result keeps the ",
            )
            + t(f"của {left.name}", f"names of {left.name}")
        )
    if operator in ("INTERSECT", "EXCEPT"):
        notes.append(
            t(
                f"{operator} cũng bỏ dòng trùng; {operator} ALL thì giữ",
                f"{operator} also removes duplicates; {operator} ALL keeps them",
            )
        )
    if operator != "UNION ALL" and "removed" in statuses:
        notes.append(
            t(
                "DuckDB không cho biết nó giữ dòng nào "
                "trong các dòng bằng nhau; dòng đầu tiên theo ",
                "DuckDB does not say which of several equal rows it keeps; the first in written ",
            )
            + t(
                "thứ tự viết được hiện là giữ lại (kết quả vẫn như nhau)",
                "order is shown as kept (the result is the same)",
            )
        )
    return notes


def _combine(
    engine: Engine,
    node: exp.SetOperation,
    left: _Side,
    right: _Side,
    run: Run,
    make_step: Callable[..., Any],
    created: list[str],
) -> tuple[_Side, Any]:
    operator = _operator(node)
    rows = _counts(run, left, right)
    statuses, reasons = _statuses(operator, rows, left, right)
    name = f"{_wrapped(left.name)} {operator} {_wrapped(right.name)}"
    for side in (left, right):
        detail = side.last.detail
        if "cte_result" not in detail:
            # An earlier combine step, read by this one: it gets a name for links.
            detail["cte_result"] = {
                "name": side.name,
                "kind": "set",
                "columns": side.names,
                "rows": side.count,
                "notes": [],
                "read_by": [],
            }
        detail["cte_result"]["read_by"].append(operator)

    kept = [(r.side, r.pos) for r, st in zip(rows, statuses, strict=True) if st == "kept"]
    cols = ", ".join(_columns(len(left.names)))
    sides = (
        f'SELECT 0 AS __side, "{RID}" AS __pos, {cols} FROM {quote(left.internal)} '
        f'UNION ALL SELECT 1, "{RID}", {cols} FROM {quote(right.internal)}'
    )
    if kept:
        pairs = ", ".join(f"({s}, {p}, {i + 1})" for i, (s, p) in enumerate(kept))
        internal = _keep(
            engine,
            f'SELECT k.rid AS "{RID}", {cols} FROM ({sides}) s JOIN (VALUES {pairs}) '
            "k(side, pos, rid) ON s.__side = k.side AND s.__pos = k.pos ORDER BY k.rid",
            created,
        )
    else:
        internal = _keep(
            engine, f'SELECT 0::BIGINT AS "{RID}", {cols} FROM ({sides}) WHERE false', created
        )

    step = make_step(
        "setop",
        operator,
        node.sql("duckdb"),
        list(left.names),
        [r.values for r in rows],
        statuses,
        reasons,
        [],
        [],
        {
            "set_op": {
                "operator": operator,
                "name": name,
                "inputs": [
                    {"name": left.name, "rows": left.count},
                    {"name": right.name, "rows": right.count},
                ],
                "sides": [r.side for r in rows],
                # Per row: whether the other side has an equal row (spec 024 diagram).
                "other": [(r.right_n if r.side == 0 else r.left_n) > 0 for r in rows],
            },
            "notes": _notes(operator, rows, statuses, left, right),
        },
    )
    return _Side(name, internal, list(left.names), len(kept), step), step


def _wrapped(name: str) -> str:
    return f"({name})" if " " in name and not name.startswith("query ") else name


def _part(node: exp.Expression) -> exp.Expression:
    return node.this if isinstance(node, exp.Subquery) else node


def build_setop_steps(
    engine: Engine,
    query: exp.SetOperation,
    build: Callable[..., list[Any]],
    numbering: Iterator[int],
    run: Run,
    make_step: Callable[..., Any],
) -> list[Any]:
    """Each query's steps (scope "query k"), one combine step per operator in the order
    DuckDB applies them, then ORDER BY / LIMIT over the whole result."""
    # DuckDB's own message for parts that do not fit (column count, types).
    engine.con.execute(f"DESCRIBE {query.sql('duckdb')}")
    created: list[str] = []
    steps: list[Any] = []

    def walk(node: exp.Expression) -> _Side:
        part = _part(node)
        if isinstance(part, exp.Select):
            name = f"query {next(numbering)}"
            side, own = _leaf(engine, part, name, build, created, path_of(part, query))
            steps.extend(own)
            return side
        assert isinstance(part, exp.SetOperation)
        left = walk(part.this)
        right = walk(part.expression)
        side, step = _combine(engine, part, left, right, run, make_step, created)
        # The operator node: its keyword, and the sides it reads (spec 012).
        step._rel = path_of(part, query)
        steps.append(step)
        return side

    try:
        result = walk(query)
        tail = _tail_steps(query, result, build)
        if not tail:
            result.last.detail["notes"].append(
                t(
                    "không có ORDER BY, nên thứ tự của kết quả không được đảm bảo",
                    "there is no ORDER BY, so the order of the result is not guaranteed",
                )
            )
        steps.extend(tail)
    finally:
        for internal in created:
            engine.con.execute(f"DROP TABLE IF EXISTS {quote(internal)}")
    return steps


def _tail_steps(query: exp.SetOperation, result: _Side, build: Callable[..., list[Any]]):
    """ORDER BY / LIMIT / OFFSET over the whole result: the same steps as for any query,
    over the result's rows, linked back to the combine step's kept rows."""
    if not any(query.args.get(a) for a in ("order", "limit", "offset")):
        return []
    if any(n == "" for n in result.names):
        raise UnsupportedFeature("ORDER BY on unnamed columns of a set operation")
    select = exp.select(
        *(
            exp.alias_(exp.column(c), name, quoted=True)
            for c, name in zip(_columns(len(result.names)), result.names, strict=True)
        )
    ).from_(exp.to_table(result.internal))
    for arg in ("order", "limit", "offset"):
        if query.args.get(arg):
            select.set(arg, query.args[arg].copy())
    own = [s for s in build(select.sql("duckdb")) if s.kind in ("order", "limit")]
    kept = [i + 1 for i, st in enumerate(result.last.row_status) if st == "kept"]
    first = own[0]
    first.detail["previous_rows"] = [kept[p - 1] for p in first.detail["previous_rows"]]
    without_limit = query.copy()
    without_limit.set("limit", None)
    without_limit.set("offset", None)
    for step in own:
        step.sql = (without_limit if step.kind == "order" else query).sql("duckdb")
    return own
