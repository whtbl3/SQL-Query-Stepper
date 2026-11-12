"""WITH RECURSIVE (spec 021): a recursive CTE run one round at a time.

`starting part UNION [ALL] recursive part`: the starting part's rows are round 0; each
round runs the recursive part on the rows the previous round added (a temp table under
the CTE's column names and the starting part's types); under UNION a produced row that
equals a row found before (NULLs equal) or an earlier row of the same round is dropped;
the loop stops when a round adds nothing. DuckDB computes every round and every check
(ADR 0001); Python only counts and words them.
"""

import itertools
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from sqlglot import exp

from sqlstepper.cte import _rewrite, quote, set_scope
from sqlstepper.engine import RID, Engine, is_hidden
from sqlstepper.errors import StepError, UnsupportedFeature
from sqlstepper.paths import Path, path_of

from .i18n import t

MAX_ROUNDS = 100
MAX_ROWS = 10_000

_counter = itertools.count()


def _part(node: exp.Expression) -> exp.Expression:
    return node.this if isinstance(node, exp.Subquery) else node


def _self_references(node: exp.Expression, name: str) -> list[exp.Table]:
    return [
        t
        for t in node.find_all(exp.Table)
        if not t.args.get("db") and t.name.lower() == name.lower()
    ]


def is_recursive(cte: exp.CTE) -> bool:
    """A CTE of WITH RECURSIVE that reads itself."""
    return bool(_self_references(cte.this, cte.alias))


@dataclass
class Recursive:
    internal: str
    steps: list[Any]
    result: dict[str, Any]
    # Temp tables holding each round's input, shown under the CTE's name.
    inputs: list[str]


def _check_shape(cte: exp.CTE) -> tuple[exp.Expression, exp.Expression, bool]:
    name = cte.alias
    body = cte.this
    if not isinstance(body, exp.Union):
        raise UnsupportedFeature("a recursive CTE that is not starting part UNION recursive part")
    anchor, step = _part(body.this), _part(body.expression)
    if isinstance(anchor, exp.SetOperation) or isinstance(step, exp.SetOperation):
        raise UnsupportedFeature("a recursive CTE with more than two parts")
    if _self_references(anchor, name):
        raise UnsupportedFeature("a recursive CTE whose starting part reads itself")
    if len(_self_references(step, name)) > 1:
        raise UnsupportedFeature("a recursive part that reads its CTE more than once")
    return anchor, step, bool(body.args.get("distinct"))


def build_recursive(
    engine: Engine,
    cte: exp.CTE,
    rel: Path,
    ctes: dict[str, tuple[str, str]],
    reads: dict[str, list[str | None]],
    build: Callable[..., list[Any]],
    make_step: Callable[..., Any],
    chosen: int | None,
    created: list[str],
) -> Recursive:
    name = cte.alias
    anchor, step_part, distinct = _check_shape(cte)
    union = "UNION" if distinct else "UNION ALL"

    # Round 0: the starting part, stepped through like any query.
    anchor_sql = _rewrite(anchor.copy(), ctes, reads, name).sql("duckdb")
    anchor_steps = build(anchor_sql, rel + path_of(anchor, cte.this))
    set_scope(anchor_steps, name)

    described = [
        d for d in engine.con.execute(f"DESCRIBE {anchor_sql}").fetchall() if not is_hidden(d[0])
    ]
    names = [c.name for c in cte.args["alias"].columns or []] or [d[0] for d in described]
    if len(names) != len(described):
        raise StepError(
            t(
                f"{name} đặt tên {len(names)} cột nhưng phần khởi đầu của nó trả về "
                f"{len(described)} cột.",
                f"{name} names {len(names)} columns but its starting part returns "
                f"{len(described)} columns.",
            )
        )
    types = [d[1] for d in described]
    cols = ", ".join(quote(c) for c in names)
    typed = ", ".join(f"{quote(c)} {t}" for c, t in zip(names, types, strict=True))

    def table(prefix: str) -> str:
        internal = f"__{prefix}_{next(_counter)}_{name}"
        created.append(internal)
        return internal

    found = table("rfound")  # every row kept so far, with its round
    engine.con.execute(
        f'CREATE TEMP TABLE {quote(found)} ("{RID}" BIGINT, __round INTEGER, {typed})'
    )

    rows: list[list[Any]] = []
    statuses: list[str] = []
    reasons: list[str | None] = []
    round_of: list[int] = []
    rounds: list[dict[str, Any]] = []
    inputs: list[str] = []

    def run_round(k: int, produced_sql: str, read: int) -> str:
        """Check round k's produced rows, keep the new ones; return their temp table."""
        renamed = ", ".join(
            f"{quote(v[0])} AS {quote(c)}"
            for v, c in zip(
                [
                    d
                    for d in engine.con.execute(f"DESCRIBE {produced_sql}").fetchall()
                    if not is_hidden(d[0])
                ],
                names,
                strict=True,
            )
        )
        # The round's rows, kept once, so every check reads the same rows in one order.
        produced = table("rproduced")
        engine.con.execute(
            f"CREATE TEMP TABLE {quote(produced)} AS SELECT row_number() OVER () AS __pos, "
            f"{renamed} FROM ({produced_sql}) AS _p"
        )
        equal = " AND ".join(f"f.{quote(c)} IS NOT DISTINCT FROM p.{quote(c)}" for c in names)
        partition = ", ".join(f"p.{quote(c)}" for c in names)
        checked = engine.con.execute(
            f"SELECT p.__pos, {', '.join(f'p.{quote(c)}' for c in names)}, "
            f"row_number() OVER (PARTITION BY {partition} ORDER BY p.__pos) AS __copy, "
            f"first_value(p.__pos) OVER (PARTITION BY {partition} ORDER BY p.__pos) AS __first, "
            f"(SELECT min(f.__round) FROM {quote(found)} f WHERE {equal}) AS __seen "
            f"FROM {quote(produced)} p ORDER BY p.__pos"
        ).fetchall()
        offset = len(rows)
        kept: list[int] = []
        dropped = 0
        for pos, *values, copy, first, seen in checked:
            values = values[: len(names)]
            if distinct and seen is not None:
                status, reason = (
                    "removed",
                    t(f"đã tìm thấy ở vòng {seen}", f"already found in round {seen}"),
                )
            elif distinct and copy > 1:
                status, reason = (
                    "removed",
                    t(f"giống dòng #{offset + first}", f"same as row #{offset + first}"),
                )
            else:
                status, reason = "kept", None
                kept.append(pos)
            dropped += status == "removed"
            rows.append([k, *values])
            statuses.append(status)
            reasons.append(reason)
            round_of.append(k)
        added = table("rround")
        keep = ", ".join(str(p) for p in kept) or "NULL"
        engine.con.execute(f'CREATE TEMP TABLE {quote(added)} ("{RID}" BIGINT, {typed})')
        engine.con.execute(
            f"INSERT INTO {quote(added)} SELECT row_number() OVER (ORDER BY __pos), {cols} "
            f"FROM {quote(produced)} WHERE __pos IN ({keep})"
        )
        engine.con.execute(
            f"INSERT INTO {quote(found)} SELECT (SELECT count(*) FROM {quote(found)}) + "
            f'row_number() OVER (ORDER BY "{RID}"), {k}, {cols} FROM {quote(added)}'
        )
        rounds.append({"round": k, "read": read, "added": len(kept), "dropped": dropped})
        if len(rows) > MAX_ROWS:
            raise StepError(
                t(
                    f"{name} dừng sau {len(rows):,} dòng (vòng {k}); chỉ hiện được tối đa ",
                    f"{name} stopped after {len(rows):,} rows (round {k}); up to {MAX_ROWS:,} ",
                )
                + t(
                    f"{MAX_ROWS:,} dòng. Hãy kiểm tra điều kiện dùng để kết thúc phép đệ quy.",
                    "can be shown. Check the condition that should end the recursion.",
                )
            )
        return added

    previous = run_round(0, anchor_sql, 0)
    recursive_sql = _rewrite(step_part.copy(), ctes, reads, name)
    k = 0
    while rounds[-1]["added"] > 0:
        k += 1
        if k > MAX_ROUNDS:
            raise StepError(
                t(
                    f"{name} vẫn đang thêm dòng sau {MAX_ROUNDS} vòng, nên đã bị dừng. ",
                    f"{name} was still adding rows after {MAX_ROUNDS} rounds, so it was stopped. ",
                )
                + t(
                    "Hãy kiểm tra điều kiện dùng để kết thúc phép đệ quy",
                    "Check the condition that should end the recursion",
                )
                + (
                    t(
                        ", hoặc dùng UNION thay cho UNION ALL để bỏ các dòng trùng.",
                        ", or use UNION instead of UNION ALL to drop repeated rows.",
                    )
                    if not distinct
                    else "."
                )
            )
        inputs.append(previous)
        produced = _pointed(recursive_sql, name, previous).sql("duckdb")
        previous = run_round(k, produced, rounds[-1]["added"])
    last = rounds[-1]["round"]

    # The CTE's table: every round's kept rows, in round order.
    internal = f"__cte_{next(_counter)}_{name}"
    engine.con.execute(
        f'CREATE TEMP TABLE {quote(internal)} AS SELECT row_number() OVER (ORDER BY "{RID}") '
        f'AS "{RID}", {cols} FROM {quote(found)}'
    )
    created.append(internal)
    total = sum(r["added"] for r in rounds)

    choice = min(max(chosen or 1, 1), last) if last >= 1 else None
    notes = [
        t(
            "vòng 0 là phần khởi đầu; mỗi vòng chạy phần đệ quy trên các dòng mà vòng trước ",
            "round 0 is the starting part; each round runs the recursive part on the rows ",
        )
        + t(
            f"thêm vào; vòng {last} không thêm được gì, nên phép đệ quy dừng",
            f"the round before added; round {last} added nothing, so the recursion stopped",
        )
    ]
    if distinct and any(r["dropped"] for r in rounds):
        notes.append(
            t(
                "UNION bỏ các dòng đã tìm thấy, nên một dòng lặp lại không thể bắt đầu vòng mới ",
                "UNION drops rows already found, so a repeated row cannot start another round ",
            )
            + t(
                "(nhờ vậy vòng lặp được cắt); UNION ALL thì sẽ giữ chúng",
                "(this is what ends a cycle); UNION ALL would keep them",
            )
        )
    result = {"name": name, "kind": "cte", "columns": names, "rows": total, "notes": []}
    iterations = make_step(
        "iterations",
        f"ITERATIONS {name}",
        cte.this.sql("duckdb"),
        ["round", *names],
        rows,
        statuses,
        reasons,
        [],
        [],
        {
            "cte": name,
            "union": union,
            "rounds": rounds,
            "round_of_row": round_of,
            "chosen": choice,
            "notes": notes,
            "cte_result": result,
        },
    )
    iterations.scope = name
    iterations._rel = rel

    own = [*anchor_steps, iterations]
    if choice is not None:
        source = inputs[choice - 1]
        round_steps = build(
            _pointed(recursive_sql, name, source).sql("duckdb"),
            rel + path_of(step_part, cte.this),
        )
        set_scope(round_steps, name)
        first = round_steps[0]
        read = rounds[choice - 1]["added"]
        first.detail = {
            **(first.detail or {}),
            "notes": [
                *((first.detail or {}).get("notes") or []),
                t(
                    f"{name} ở đây là {read} dòng mà vòng {choice - 1} thêm vào ",
                    f"{name} here is the {read} {'row' if read == 1 else 'rows'} round ",
                )
                + t(
                    f"(vòng {choice} của phép đệ quy)",
                    f"{choice - 1} added (round {choice} of the recursion)",
                ),
            ],
        }
        own += round_steps
    return Recursive(internal, own, result, inputs)


def _pointed(node: exp.Expression, name: str, internal: str) -> exp.Expression:
    """The recursive part with its reference to the CTE pointed at a round's input."""

    def replace(n: exp.Expression) -> exp.Expression:
        if isinstance(n, exp.Table) and not n.args.get("db") and n.name.lower() == name.lower():
            table = n.copy()
            table.set("this", exp.to_identifier(internal))
            if not table.alias:
                table.set("alias", exp.TableAlias(this=exp.to_identifier(name)))
            return table
        return n

    return node.copy().transform(replace)
