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
    return f"{n} {word}" if n == 1 else f"{n} {word}s"


def _bound(value: object, side: str | None, kind: str) -> str:
    text = value.sql("duckdb") if isinstance(value, exp.Expression) else str(value or "")
    if text.upper() == "UNBOUNDED":
        return "the start of the partition" if side == "PRECEDING" else "the end of the partition"
    if text.upper() == "CURRENT ROW":
        return "this row and its ties" if kind == "RANGE" else "this row"
    n = int(text) if text.isdigit() else text
    word = "row" if kind == "ROWS" else "value step"
    direction = "before" if side == "PRECEDING" else "after"
    return f"{_plural(n, word) if isinstance(n, int) else f'{n} {word}s'} {direction}"


def frame_text(fn: WindowFn) -> str:
    """The frame in words, the same for every row of the step."""
    if not uses_frame(fn):
        return f"frames do not apply to {function_name(fn.func)}"
    if fn.frame is None:
        if not fn.order:
            return "the whole partition"
        return (
            "from the start of the partition to this row, plus the rows tied with it "
            "(the default RANGE frame)"
        )
    kind = (fn.frame.args.get("kind") or "ROWS").upper()
    start = _bound(fn.frame.args.get("start"), fn.frame.args.get("start_side"), kind)
    end_value = fn.frame.args.get("end") or "CURRENT ROW"
    end = _bound(end_value, fn.frame.args.get("end_side"), kind)
    # "1 row after" reads as "1 row after this row" at the end of the sentence.
    relative = " this row" if end.endswith(("before", "after")) else ""
    return f"{kind} from {start} to {end}{relative}"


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
            text = f"row {value} of {size} in its partition"
        elif name == "RANK":
            verb = "comes" if value - 1 == 1 else "come"
            text = f"RANK {value}: {_plural(value - 1, 'row')} {verb} before"
            if peers > 1:
                text += "; tied rows share a rank"
        elif name == "DENSE_RANK":
            verb = "comes" if value - 1 == 1 else "come"
            text = f"DENSE_RANK {value}: {_plural(value - 1, 'distinct value')} {verb} before"
        elif name == "NTILE":
            text = f"bucket {value}: the {size} rows of the partition are split into "
            text += f"{fn.func.this.sql('duckdb')} buckets as evenly as possible"
        elif name == "PERCENT_RANK":
            text = (
                "only one row in the partition → 0"
                if size == 1
                else f"(RANK {rank} − 1) / ({size} rows − 1) = {sql_literal(value)}"
            )
        elif name == "CUME_DIST":
            upto = (rank or 1) + peers - 1
            text = f"{upto} of {size} rows come up to this row and its ties = {sql_literal(value)}"
        elif name in NAVIGATION:
            n = _offset(fn.func)
            direction = "before" if name == "LAG" else "after"
            source = r.get("__src")
            if source is not None:
                text = f"value of row #{row_of(source) + 1} ({_plural(n, 'row')} {direction})"
            else:
                default = fn.func.args.get("default")
                fallback = f"default {default.sql('duckdb')}" if default is not None else "NULL"
                text = f"no row {n} {direction} in this partition → {fallback}"
        elif name in VALUE_PICKERS:
            source = r.get("__src")
            where = {
                "FIRST_VALUE": "the first row of this row's frame",
                "LAST_VALUE": "the last row of this row's frame",
                "NTH_VALUE": f"row {_offset(fn.func)} of this row's frame",
            }[name]
            text = (
                f"value of row #{row_of(source) + 1}, {where}"
                if source is not None
                else f"this row's frame has fewer than {_offset(fn.func)} rows → NULL"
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
            "with ORDER BY and no frame, the frame is RANGE BETWEEN UNBOUNDED PRECEDING AND "
            "CURRENT ROW: rows tied with the current one are all included, so tied rows get "
            "the same value (write ROWS BETWEEN … to count row by row)"
        )
    if name == "LAST_VALUE" and default_range:
        notes.append(
            "LAST_VALUE with the default frame sees only up to this row and its ties, not the "
            "end of the partition; use ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED "
            "FOLLOWING for the partition's last value"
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
