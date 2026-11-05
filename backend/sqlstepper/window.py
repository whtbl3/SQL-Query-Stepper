"""Window functions: find them, resolve their windows, and explain each row's value (spec 007).

DuckDB computes every value, every frame (as the list of row ids in it) and every rank
(ADR 0001); this module only decides what to ask for and puts the answers into words.
"""

from dataclasses import dataclass, field
from typing import Any

from sqlglot import exp

from sqlstepper.astutil import find_outside_subqueries
from sqlstepper.errors import UnsupportedFeature
from sqlstepper.grouping import calculation
from sqlstepper.joins import sql_literal


@dataclass
class WindowFn:
    """One window function in the SELECT list, with its window resolved."""

    node: exp.Window
    func: exp.Expression
    partition: list[exp.Expression]
    order: list[exp.Ordered]
    frame: exp.Expression | None
    label: str  # as written: "SUM(x) OVER (PARTITION BY g ORDER BY x)"
    result_name: str  # the SELECT alias, or the label
    shared_with: list[str] = field(default_factory=list)
    # Where the query uses this function: SELECT outputs (by alias) and QUALIFY.
    uses: list[dict[str, str]] = field(default_factory=list)

    def over(self, func_sql: str) -> str:
        """`func_sql` over this function's resolved window, e.g. a LIST of row ids."""
        window = exp.Window(
            this=exp.maybe_parse(func_sql, dialect="duckdb"),
            partition_by=[p.copy() for p in self.partition] or None,
            order=exp.Order(expressions=[o.copy() for o in self.order]) if self.order else None,
            spec=self.frame.copy() if self.frame is not None else None,
            over="OVER",
        )
        return window.sql("duckdb")

    def window_key(self) -> str:
        """Same text for functions over the same window."""
        return self.over("COUNT(*)")


def _check_supported(node: exp.Window) -> None:
    if isinstance(node.this, exp.Filter):
        raise UnsupportedFeature("FILTER on a window function")
    if isinstance(node.this, exp.IgnoreNulls):
        raise UnsupportedFeature("IGNORE NULLS")
    if node.this.find(exp.Window):
        raise UnsupportedFeature("window function inside a window")
    spec = node.args.get("spec")
    if spec is not None:
        if (spec.args.get("kind") or "").upper() == "GROUPS":
            raise UnsupportedFeature("GROUPS frame")
        if spec.args.get("exclude"):
            raise UnsupportedFeature("EXCLUDE in a window frame")


def _name(alias: exp.Expression | str | None) -> str | None:
    if alias is None:
        return None
    return alias.name if isinstance(alias, exp.Expression) else str(alias)


def find_windows(select: exp.Select) -> list[WindowFn]:
    """Window functions of the SELECT list in order of appearance, each once."""
    order = select.args.get("order")
    if order is not None and order.find(exp.Window):
        raise UnsupportedFeature("window function in ORDER BY")

    named = {
        _name(w.this).lower(): w
        for w in select.args.get("windows") or []
        if _name(w.this) is not None
    }
    found: list[WindowFn] = []
    seen: set[str] = set()
    for expression in select.expressions:
        for node in find_outside_subqueries(expression, exp.Window):
            _check_supported(node)
            label = node.sql("duckdb")
            if label in seen:
                continue
            seen.add(label)
            base = named.get((_name(node.args.get("alias")) or "").lower())
            own_order = node.args.get("order")
            base_order = base.args.get("order") if base is not None else None
            chosen_order = own_order or base_order
            alias = (
                expression.alias
                if isinstance(expression, exp.Alias) and expression.this is node
                else None
            )
            found.append(
                WindowFn(
                    node=node,
                    func=node.this,
                    partition=list(
                        node.args.get("partition_by")
                        or (base.args.get("partition_by") if base is not None else None)
                        or []
                    ),
                    order=list(chosen_order.expressions) if chosen_order else [],
                    frame=node.args.get("spec")
                    or (base.args.get("spec") if base is not None else None),
                    label=label,
                    result_name=alias or label,
                )
            )
    qualify = select.args.get("qualify")
    for fn in found:
        fn.uses = [
            {"kind": "column", "name": e.alias if isinstance(e, exp.Alias) else e.sql("duckdb")}
            for e in select.expressions
            if any(w.sql("duckdb") == fn.label for w in e.find_all(exp.Window))
        ]
        if qualify is not None and any(
            w.sql("duckdb") == fn.label for w in qualify.find_all(exp.Window)
        ):
            fn.uses.append({"kind": "clause", "name": "QUALIFY"})
        fn.shared_with = [
            other.label
            for other in found
            if other is not fn and other.window_key() == fn.window_key()
        ]
    return found


RANKING = {"ROW_NUMBER", "RANK", "DENSE_RANK", "NTILE", "PERCENT_RANK", "CUME_DIST"}
NAVIGATION = {"LAG", "LEAD"}
VALUE_PICKERS = {"FIRST_VALUE", "LAST_VALUE", "NTH_VALUE"}


def function_name(func: exp.Expression) -> str:
    return func.name.upper() if isinstance(func, exp.Anonymous) else func.sql_name().upper()


def uses_frame(fn: WindowFn) -> bool:
    """Ranking and LAG/LEAD ignore the frame; aggregates and *_VALUE read it."""
    return function_name(fn.func) not in RANKING | NAVIGATION


def window_projections(fn: WindowFn, rid_sql: str) -> dict[str, str]:
    """Hidden columns DuckDB computes for a window step, by name."""
    partition = ", ".join(p.sql("duckdb") for p in fn.partition)
    by = f"PARTITION BY {partition} " if partition else ""
    order = ", ".join(o.sql("duckdb") for o in fn.order)
    keys = ", ".join(o.this.sql("duckdb") for o in fn.order)
    # Partitions numbered in a stable order, NULL partition last.
    partition_order = ", ".join(f"{p.sql('duckdb')} NULLS LAST" for p in fn.partition)
    hidden = {
        "__val": fn.over(fn.func.sql("duckdb")),
        "__part": f"DENSE_RANK() OVER (ORDER BY {partition_order})" if partition else "1",
        "__in_part": f"ROW_NUMBER() OVER ({by}ORDER BY {order + ', ' if order else ''}{rid_sql})",
        "__size": f"COUNT(*) OVER ({by.strip()})",
        "__peers": f"COUNT(*) OVER (PARTITION BY {', '.join(filter(None, [partition, keys]))})"
        if keys
        else "1",
    }
    if uses_frame(fn):
        hidden["__frame"] = fn.over(f"LIST({rid_sql})")
    if fn.order:
        hidden["__rank"] = fn.over("RANK()")
    name = function_name(fn.func)
    if name in NAVIGATION:
        hidden["__src"] = fn.over(f"{name}({rid_sql}, {_offset(fn.func)})")
    elif name in VALUE_PICKERS:
        nth = f", {_offset(fn.func)}" if name == "NTH_VALUE" else ""
        hidden["__src"] = fn.over(f"{name}({rid_sql}{nth})")
    arg = fn.func.this if isinstance(fn.func.this, exp.Expression) else None
    if arg is not None and not isinstance(arg, exp.Star):
        hidden["__arg"] = arg.sql("duckdb")
    for i, p in enumerate(fn.partition):
        hidden[f"__pk_{i}"] = p.sql("duckdb")
    return hidden


def _offset(func: exp.Expression) -> int:
    offset = func.args.get("offset")
    return int(offset.this) if isinstance(offset, exp.Literal) else 1


def _plural(n: int, word: str) -> str:
    """3 dòng: Vietnamese has no plural."""
    return f"{n} {word}"


def _bound(value: object, side: str | None, kind: str) -> str:
    text = value.sql("duckdb") if isinstance(value, exp.Expression) else str(value or "")
    if text.upper() == "UNBOUNDED":
        return "đầu phân vùng" if side == "PRECEDING" else "cuối phân vùng"
    if text.upper() == "CURRENT ROW":
        return "dòng này và các dòng bằng nó" if kind == "RANGE" else "dòng này"
    word = "dòng" if kind == "ROWS" else "bước giá trị"
    direction = "trước" if side == "PRECEDING" else "sau"
    return f"{text} {word} {direction}"


def frame_text(fn: WindowFn) -> str:
    """The frame in words, the same for every row of the step."""
    if not uses_frame(fn):
        return f"frame không áp dụng cho {function_name(fn.func)}"
    if fn.frame is None:
        if not fn.order:
            return "cả phân vùng"
        return "từ đầu phân vùng đến dòng này, cộng các dòng bằng nó (frame RANGE mặc định)"
    kind = (fn.frame.args.get("kind") or "ROWS").upper()
    start = _bound(fn.frame.args.get("start"), fn.frame.args.get("start_side"), kind)
    end_value = fn.frame.args.get("end") or "CURRENT ROW"
    end = _bound(end_value, fn.frame.args.get("end_side"), kind)
    # "1 dòng sau" reads as "1 dòng sau dòng này" at the end of the sentence.
    relative = " dòng này" if end.endswith(("trước", "sau")) else ""
    return f"{kind} từ {start} đến {end}{relative}"


def explain_window(
    fn: WindowFn, named: list[dict[str, Any]], frames: list[list[int]] | None, row_of: Any
) -> tuple[list[str], list[str]]:
    """Per row, how its value came about; and notes for the whole step.

    `named` are DuckDB's rows (with the hidden columns); `row_of(row id)` gives the step row
    a row id is shown at.
    """
    name = function_name(fn.func)
    reasons: list[str] = []
    for i, r in enumerate(named):
        value, size = r["__val"], r["__size"]
        rank, peers = r.get("__rank"), r["__peers"]
        if name == "ROW_NUMBER":
            text = f"dòng {value}/{size} trong phân vùng của nó"
        elif name == "RANK":
            text = f"RANK {value}: có {_plural(value - 1, 'dòng')} đứng trước"
            if peers > 1:
                text += "; các dòng bằng nhau chung một hạng"
        elif name == "DENSE_RANK":
            text = f"DENSE_RANK {value}: có {_plural(value - 1, 'giá trị khác nhau')} đứng trước"
        elif name == "NTILE":
            text = f"nhóm {value}: {size} dòng của phân vùng được chia thành "
            text += f"{fn.func.this.sql('duckdb')} nhóm đều nhất có thể"
        elif name == "PERCENT_RANK":
            text = (
                "phân vùng chỉ có một dòng → 0"
                if size == 1
                else f"(RANK {rank} − 1) / ({size} dòng − 1) = {sql_literal(value)}"
            )
        elif name == "CUME_DIST":
            upto = (rank or 1) + peers - 1
            text = (
                f"{upto}/{size} dòng tính đến dòng này và các dòng bằng nó = {sql_literal(value)}"
            )
        elif name in NAVIGATION:
            n = _offset(fn.func)
            direction = "trước" if name == "LAG" else "sau"
            source = r.get("__src")
            if source is not None:
                text = f"giá trị của dòng #{row_of(source) + 1} ({_plural(n, 'dòng')} {direction})"
            else:
                default = fn.func.args.get("default")
                fallback = f"mặc định {default.sql('duckdb')}" if default is not None else "NULL"
                text = f"không có dòng {n} {direction} trong phân vùng này → {fallback}"
        elif name in VALUE_PICKERS:
            source = r.get("__src")
            where = {
                "FIRST_VALUE": "dòng đầu của frame của dòng này",
                "LAST_VALUE": "dòng cuối của frame của dòng này",
                "NTH_VALUE": f"dòng {_offset(fn.func)} của frame của dòng này",
            }[name]
            text = (
                f"giá trị của dòng #{row_of(source) + 1}, {where}"
                if source is not None
                else f"frame của dòng này có ít hơn {_offset(fn.func)} dòng → NULL"
            )
        elif isinstance(fn.func, exp.AggFunc) and frames is not None:
            inputs = [named[k].get("__arg") for k in frames[i]] if "__arg" in r else []
            text = calculation(fn.func, value, inputs, len(frames[i]))
        else:
            text = f"{fn.func.sql('duckdb')} = {sql_literal(value)}"
        reasons.append(text)

    notes: list[str] = []
    default_range = fn.frame is None and bool(fn.order) and uses_frame(fn)
    if default_range and any(r["__peers"] > 1 for r in named):
        notes.append(
            "có ORDER BY mà không có frame thì frame là RANGE BETWEEN UNBOUNDED PRECEDING AND "
            "CURRENT ROW: mọi dòng bằng dòng hiện tại đều được tính, nên các dòng bằng nhau "
            "nhận cùng một giá trị (viết ROWS BETWEEN … để tính từng dòng)"
        )
    if name == "LAST_VALUE" and default_range:
        notes.append(
            "LAST_VALUE với frame mặc định chỉ thấy đến dòng này và các dòng bằng nó, không "
            "đến cuối phân vùng; dùng ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED "
            "FOLLOWING để lấy giá trị cuối của phân vùng"
        )
    return reasons, notes


@dataclass
class WindowGroup:
    """Window functions over the same window: DuckDB computes them together, one step."""

    functions: list[WindowFn]

    @property
    def label(self) -> str:
        """The window alone: "OVER (PARTITION BY department)"."""
        return self.functions[0].over("COUNT(*)").removeprefix("COUNT(*) ")


def group_windows(functions: list[WindowFn]) -> list[WindowGroup]:
    """Group functions by their resolved window, in order of first appearance."""
    groups: dict[str, WindowGroup] = {}
    for fn in functions:
        groups.setdefault(fn.window_key(), WindowGroup([])).functions.append(fn)
    return list(groups.values())


_PER_FUNCTION = ("__val", "__arg", "__src")


def group_projections(group: WindowGroup, rid_sql: str) -> dict[str, str]:
    """Hidden columns for a window step: per-function ones get a `_j` suffix, the rest
    (partition, order, frame, ties) are the same for every function and computed once."""
    merged: dict[str, str] = {}
    for j, fn in enumerate(group.functions):
        for name, sql in window_projections(fn, rid_sql).items():
            if name in _PER_FUNCTION:
                merged[f"{name}_{j}"] = sql
            else:
                merged.setdefault(name, sql)
    return merged


def function_view(named: list[dict[str, Any]], j: int) -> list[dict[str, Any]]:
    """DuckDB's rows as `explain_window` expects them for the j-th function."""
    view = []
    for r in named:
        row = {k: v for k, v in r.items() if not k.startswith(_PER_FUNCTION)}
        for name in _PER_FUNCTION:
            if f"{name}_{j}" in r:
                row[name] = r[f"{name}_{j}"]
        view.append(row)
    return view


def with_name(fn: WindowFn, text: str) -> str:
    """Prefix an explanation with its function unless it already starts with it."""
    shown = fn.func.sql("duckdb")
    if text.startswith((shown, function_name(fn.func) + " ")):
        return text
    return f"{shown}: {text}"
