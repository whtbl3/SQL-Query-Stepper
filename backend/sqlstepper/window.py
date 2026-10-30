"""Window functions: find them, resolve their windows, and explain each row's value (spec 007).

DuckDB computes every value, every frame (as the list of row ids in it) and every rank
(ADR 0001); this module only decides what to ask for and puts the answers into words.
"""

from dataclasses import dataclass, field

from sqlglot import exp

from sqlstepper.errors import UnsupportedFeature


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
        for node in expression.find_all(exp.Window):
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
    for fn in found:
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
    arg = fn.func.this if isinstance(fn.func.this, exp.Expression) else None
    if arg is not None and not isinstance(arg, exp.Star):
        hidden["__arg"] = arg.sql("duckdb")
    for i, p in enumerate(fn.partition):
        hidden[f"__pk_{i}"] = p.sql("duckdb")
    return hidden
