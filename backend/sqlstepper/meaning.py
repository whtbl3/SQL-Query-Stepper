"""What the query means, in plain words (spec 028).

Fixed rules over the user's parsed query: each step gets one sentence about its clause
(found by the step's path, as for highlights), and the query a summary of what it
returns, with one for each CTE. Pieces of SQL stay inside backticks; anything without a
wording is quoted as SQL, never dropped or guessed.
"""

from contextvars import ContextVar
from typing import Any

import sqlglot
from sqlglot import exp
from sqlglot.errors import SqlglotError
from sqlglot.optimizer.qualify import qualify

from sqlstepper.astutil import find_outside_subqueries
from sqlstepper.paths import resolve
from sqlstepper.window import find_windows, group_windows

# Spec 029: per column written without its table (by its place in the text), the table
# it comes from, in queries that read more than one. Set for the length of one call.
_owners: ContextVar[dict[tuple[int, int], str] | None] = ContextVar("owners", default=None)

Schema = dict[str, dict[str, str]]


def owners(tree: exp.Expression, schema: Schema | None) -> dict[tuple[int, int], str]:
    """SQLGlot's qualify on a copy tells each unqualified column's table; columns keep
    their place in the text, so the original tree (which keeps its USING, stars and
    names for the wording) can look them up. Unknown or ambiguous columns are left out."""
    if not schema:
        return {}
    wanted = {
        (c.this.meta["start"], c.this.meta["end"])
        for c in tree.find_all(exp.Column)
        if not c.table and "start" in c.this.meta
    }
    if not wanted:
        return {}
    try:
        qualified = qualify(
            tree.copy(),
            schema=schema,
            dialect="duckdb",
            identify=False,
            validate_qualify_columns=False,
            quote_identifiers=False,
        )
    except Exception:  # noqa: BLE001 - no table names is better than a wrong one
        return {}
    found: dict[tuple[int, int], str] = {}
    for column in qualified.find_all(exp.Column):
        place = (column.this.meta.get("start"), column.this.meta.get("end"))
        if place not in wanted or not column.table:
            continue
        select = column.find_ancestor(exp.Select)
        if select is None or not select.args.get("joins"):
            continue  # one table: nothing to tell apart
        sources = [select.args["from_"].this, *(j.this for j in select.args["joins"])]
        named = [s for s in sources if s.alias_or_name == column.table]
        if len(named) == 1:
            source = named[0]
            found[place] = source.name if isinstance(source, exp.Table) else column.table
    return found


def code(node: exp.Expression | str) -> str:
    if isinstance(node, exp.Column) and not node.table:
        owner = (_owners.get() or {}).get((node.this.meta.get("start"), node.this.meta.get("end")))
        if owner:
            return f"`{node.sql(dialect='duckdb')}` of `{owner}`"
    text = node if isinstance(node, str) else node.sql(dialect="duckdb")
    return f"`{text}`"


def _join_words(items: list[str], last: str = "and") -> str:
    if len(items) <= 1:
        return "".join(items)
    return f"{', '.join(items[:-1])} {last} {items[-1]}"


# ---------- Expressions ----------

_COMPARE = {
    exp.EQ: "is",
    exp.NEQ: "is not",
    exp.GT: "is more than",
    exp.GTE: "is at least",
    exp.LT: "is less than",
    exp.LTE: "is at most",
    exp.NullSafeEQ: "is the same as",
    exp.NullSafeNEQ: "is not the same as",
}


def _value(node: exp.Expression) -> str:
    """A value or a column: literals as written, the rest in backticks."""
    if isinstance(node, exp.Literal):
        return node.sql(dialect="duckdb")
    if isinstance(node, exp.Null):
        return "NULL"
    if isinstance(node, exp.Boolean):
        return "TRUE" if node.this else "FALSE"
    if isinstance(node, exp.Paren):
        return _value(node.this)
    agg = _aggregate(node)
    if agg:
        return agg
    if isinstance(node, exp.Window):
        return _window(node)
    if isinstance(node, (exp.Subquery, exp.Select)):
        return f"the value of ({subquery_words(node)})"
    return code(node)


def _aggregate(node: exp.Expression) -> str | None:
    """COUNT(*) → the number of rows, SUM(x) → the total `x`, …"""
    if isinstance(node, exp.Count):
        arg = node.this
        if arg is None or isinstance(arg, exp.Star):
            return "the number of rows"
        if isinstance(arg, exp.Distinct):
            return f"the number of different {_join_words([code(e) for e in arg.expressions])}"
        return f"the number of rows with {code(arg)}"
    words = {
        exp.Sum: "the total",
        exp.Avg: "the average",
        exp.Min: "the smallest",
        exp.Max: "the largest",
    }
    for kind, word in words.items():
        if isinstance(node, kind):
            arg = node.this
            if isinstance(arg, exp.Distinct):
                return f"{word} of the different {_join_words([code(e) for e in arg.expressions])}"
            return f"{word} {code(arg)}"
    return None


def _like(node: exp.Expression, pattern: exp.Expression, case: str) -> str:
    target = _value(node)
    if isinstance(pattern, exp.Literal) and pattern.is_string:
        p = pattern.this
        inner = p.strip("%")
        if "%" not in inner and "_" not in inner and inner:
            if p.startswith("%") and p.endswith("%") and len(p) > 1:
                return f"{target} contains '{inner}'{case}"
            if p.endswith("%") and not p.startswith("%"):
                return f"{target} starts with '{inner}'{case}"
            if p.startswith("%") and not p.endswith("%"):
                return f"{target} ends with '{inner}'{case}"
    return f"{target} matches the pattern {_value(pattern)}{case}"


def condition(node: exp.Expression, nested: bool = False) -> str:
    """A condition in words."""
    if isinstance(node, exp.Paren):
        return condition(node.this, nested)
    if isinstance(node, exp.And):
        text = f"{condition(node.left, True)} and {condition(node.right, True)}"
        return text
    if isinstance(node, exp.Or):
        text = f"{condition(node.left, True)} or {condition(node.right, True)}"
        return f"({text})" if nested else text
    if isinstance(node, exp.Not):
        inner = node.this.unnest() if isinstance(node.this, exp.Paren) else node.this
        if isinstance(inner, exp.Is):
            return f"{_value(inner.this)} is present"
        if isinstance(inner, exp.In):
            return _in(inner, negated=True)
        if isinstance(inner, exp.Exists):
            return f"there is no row in {_rows_of(inner.this)}"
        if isinstance(inner, exp.Like):
            return "not: " + _like(inner.this, inner.expression, "")
        if isinstance(inner, exp.Between):
            low, high = _value(inner.args["low"]), _value(inner.args["high"])
            return f"{_value(inner.this)} is not between {low} and {high}"
        return f"not ({condition(inner)})"
    for kind, word in _COMPARE.items():
        if isinstance(node, kind):
            return f"{_value(node.left)} {word} {_compared(node.right)}"
    if isinstance(node, exp.Is):
        if isinstance(node.expression, exp.Null):
            return f"{_value(node.this)} is missing"
        return f"{_value(node.this)} is {_value(node.expression)}"
    if isinstance(node, exp.In):
        return _in(node, negated=False)
    if isinstance(node, exp.Exists):
        return f"there is a row in {_rows_of(node.this)}"
    if isinstance(node, exp.Like):
        return _like(node.this, node.expression, "")
    if isinstance(node, exp.ILike):
        return _like(node.this, node.expression, " (ignoring case)")
    if isinstance(node, exp.Between):
        return (
            f"{_value(node.this)} is between {_value(node.args['low'])} "
            f"and {_value(node.args['high'])}"
        )
    if isinstance(node, (exp.Column, exp.Boolean)):
        return f"{_value(node)} is TRUE"
    return code(node)


def _compared(node: exp.Expression) -> str:
    """The right side of a comparison: ANY / ALL of a subquery, or a value."""
    if isinstance(node, exp.Any):
        return f"any of ({subquery_words(node.this)})"
    if isinstance(node, exp.All):
        return f"all of ({subquery_words(node.this)})"
    return _value(node)


def _in(node: exp.In, negated: bool) -> str:
    word = "is not one of" if negated else "is one of"
    query = node.args.get("query")
    if query is not None:
        return f"{_value(node.this)} {word} ({subquery_words(query)})"
    return f"{_value(node.this)} {word} {', '.join(_value(e) for e in node.expressions)}"


# ---------- Output columns ----------


def _window_fn(fn: exp.Expression) -> str:
    """A window function without its OVER: a row number, the previous `x`, …"""
    names = {
        exp.RowNumber: "a row number",
        exp.Rank: "a rank (ties share it, gaps after)",
        exp.DenseRank: "a rank (ties share it, no gaps)",
        exp.PercentRank: "a percent rank",
        exp.CumeDist: "a cumulative share",
        exp.Ntile: "a bucket number",
    }
    for kind, word in names.items():
        if isinstance(fn, kind):
            return word
    if isinstance(fn, exp.Lag):
        return f"the previous {code(fn.this)}"
    if isinstance(fn, exp.Lead):
        return f"the next {code(fn.this)}"
    if isinstance(fn, exp.FirstValue):
        return f"the first {code(fn.this)}"
    if isinstance(fn, exp.LastValue):
        return f"the last {code(fn.this)}"
    return _aggregate(fn) or code(fn)


def _over(window: exp.Window) -> str:
    parts = []
    partition = window.args.get("partition_by") or []
    if partition:
        parts.append(f"for each {_join_words([code(p) for p in partition])}")
    order = window.args.get("order")
    if order is not None:
        parts.append(f"in order of {_ordering(order.expressions)}")
    return " ".join(parts)


def _window(window: exp.Window) -> str:
    fn = window.this
    words = _window_fn(fn)
    if _aggregate(fn) and window.args.get("order") is not None:
        words = "a running " + words.removeprefix("the ")
    over = _over(window)
    return f"{words} {over}".strip()


def case_words(node: exp.Case) -> str:
    """'Champions' when `r_score` is 3 and …, 'Loyal' when …, otherwise 'Lost'."""
    subject = node.this
    parts = []
    for when in node.args.get("ifs") or []:
        test = when.this
        if subject is not None:
            test = exp.EQ(this=subject.copy(), expression=test.copy())
        parts.append(f"{_value(when.args['true'])} when {condition(test)}")
    default = node.args.get("default")
    if default is not None:
        parts.append(f"otherwise {_value(default)}")
    return ", ".join(parts)


def share(node: exp.Expression) -> tuple[exp.Expression, bool] | None:
    """X / SUM(X) OVER () (times 100, rounded): the part X of an overall total. Returns X
    and whether it is in percent."""
    if isinstance(node, exp.Round):
        node = node.this
    node = node.unnest() if isinstance(node, exp.Paren) else node
    if not isinstance(node, exp.Div):
        return None
    den = node.expression.unnest() if isinstance(node.expression, exp.Paren) else node.expression
    if isinstance(den, exp.Nullif):
        den = den.this
    if not (
        isinstance(den, exp.Window)
        and isinstance(den.this, exp.Sum)
        and not den.args.get("partition_by")
        and den.args.get("order") is None
    ):
        return None
    num = node.this.unnest() if isinstance(node.this, exp.Paren) else node.this
    percent = False
    if isinstance(num, exp.Mul):
        for a, b in ((num.this, num.expression), (num.expression, num.this)):
            if isinstance(a, exp.Literal) and a.this in ("100", "100.0"):
                num, percent = b, True
                break
    return num, percent


def strip_default(node: exp.Expression) -> exp.Expression:
    """COALESCE(x, 0) → x: the 0 only stands in when there is nothing to add up."""
    if (
        isinstance(node, exp.Coalesce)
        and len(node.expressions) == 1
        and isinstance(node.expressions[0], exp.Literal)
    ):
        return node.this
    return node


def expression_words(node: exp.Expression) -> str:
    """A computed value in words where a rule knows it, else its SQL."""
    plain = strip_default(node)
    if plain is not node:
        return f"{expression_words(plain)} (0 if there is none)"
    if isinstance(node, exp.Case):
        return case_words(node)
    if isinstance(node, exp.Window):
        return _window(node)
    found = share(node)
    if found:
        part, percent = found
        return (
            f"{expression_words(strip_default(part))} as a share of the overall total"
            f"{', in percent' if percent else ''}"
        )
    if isinstance(node, (exp.Column, exp.Literal)):
        return _value(node)
    return _aggregate(node) or code(node)


def column_words(node: exp.Expression) -> str:
    """An output column: what it shows, with its name when it has one."""
    alias = None
    if isinstance(node, exp.Alias):
        alias = node.alias
        node = node.this
    if isinstance(node, exp.Star):
        return "all columns"
    if isinstance(node, exp.Column) and isinstance(node.this, exp.Star):
        return f"all columns of {code(node.table)}"
    if isinstance(node, exp.Case) and alias:
        return f"{code(alias)} ({case_words(node)})"
    words = expression_words(node)
    return f"{words} (as {code(alias)})" if alias else words


def _ordering(ordered: list[exp.Expression]) -> str:
    items = []
    for o in ordered:
        if isinstance(o, exp.Ordered):
            item = _value(o.this)
            if o.args.get("desc"):
                item += " descending"
        else:
            item = _value(o)
        items.append(item)
    return ", then ".join(items)


# ---------- Sources ----------


def _table(node: exp.Expression | None) -> str:
    """A source as named in FROM / JOIN: `orders` (as `o`), a subquery, a list of values."""
    if node is None:
        return "nothing"
    alias = node.alias if node.alias else None
    if isinstance(node, exp.Table):
        name = code(node.name)
        return f"{name} (as {code(alias)})" if alias and alias != node.name else name
    if isinstance(node, exp.Subquery):
        inner = subquery_words(node.this)
        return f"{code(alias)}, which is ({inner})" if alias else f"({inner})"
    if isinstance(node, exp.Values):
        n = len(node.expressions)
        named = f" (as {code(alias)})" if alias and alias != "_values" else ""
        return f"a fixed list of {n} row{'s' if n != 1 else ''}{named}"
    return code(node)


def _short(node: exp.Expression) -> str:
    """A source by the name the query uses for it: its alias, or its table name."""
    if node.alias:
        return code(node.alias)
    return code(node.name) if isinstance(node, exp.Table) else "it"


def _match(join: exp.Join) -> str:
    on = join.args.get("on")
    using = join.args.get("using")
    if on is not None:
        return f" where {condition(on)}"
    if using:
        return f" where {_join_words([code(u) for u in using])} is the same on both sides"
    return ""


def join_words(join: exp.Join) -> str:
    table = _table(join.this)
    side = (join.side or "").upper()
    kind = (join.kind or "").upper()
    on = join.args.get("on")
    using = join.args.get("using")
    if kind == "CROSS" or (on is None and not using):
        return f"Pair every row with every row of {table} (all combinations)."
    match = _match(join)
    if side == "LEFT":
        return (
            f"Pair each row with the rows of {table}{match}; rows without a match are kept, "
            f"with NULLs for {_short(join.this)}."
        )
    if side == "RIGHT":
        return (
            f"Pair each row of {table} with the rows so far{match}; rows of "
            f"{_short(join.this)} without a match are kept, with NULLs for the rest."
        )
    if side == "FULL":
        return (
            f"Pair rows with the rows of {table}{match}; rows without a match on either side "
            "are kept, with NULLs for the other side."
        )
    return f"Pair each row with the rows of {table}{match}; rows without a match are dropped."


# ---------- Whole queries ----------


def _sources(select: exp.Select) -> str:
    from_ = select.args.get("from_")
    first = _table(from_.this) if from_ is not None else "nothing"
    joins = select.args.get("joins") or []
    if not joins:
        return first
    return f"{first} paired with {_join_words([_table(j.this) for j in joins])}"


def _aggregates_of(select: exp.Select) -> list[exp.Expression]:
    places = [*select.expressions]
    for a in ("having", "qualify", "order"):
        if select.args.get(a):
            places.append(select.args[a])
    return [
        n
        for place in places
        for n in find_outside_subqueries(place, exp.AggFunc)
        if not isinstance(n.parent, exp.Window)
    ]


def subquery_words(node: exp.Expression) -> str:
    """A subquery in a few words: `customer_id` of `orders` where …"""
    if isinstance(node, exp.Subquery):
        node = node.this
    if not isinstance(node, exp.Select):
        return code(node)
    columns = _join_words([column_words(e) for e in node.expressions])
    text = f"{columns} of {_sources(node)}"
    where = node.args.get("where")
    if where is not None:
        text += f" where {condition(where.this)}"
    group = node.args.get("group")
    if group is not None and group.expressions:
        text += f", per {_join_words([code(e) for e in group.expressions])}"
    return text


def _rows_of(node: exp.Expression) -> str:
    """The rows an EXISTS looks for (its SELECT list does not matter): `t` where …"""
    if isinstance(node, exp.Subquery):
        node = node.this
    if not isinstance(node, exp.Select):
        return code(node)
    where = node.args.get("where")
    return _sources(node) + (f" where {condition(where.this)}" if where is not None else "")


def select_summary(select: exp.Select) -> str:
    """What one SELECT returns, in a few short sentences."""
    group = select.args.get("group")
    keys = list(group.expressions) if group is not None else []
    columns = _join_words([column_words(e) for e in select.expressions])
    sentences = []
    if group is not None and (keys or group.args.get("all")):
        per = _join_words([code(k) for k in keys]) if keys else "combination of its plain columns"
        sentences.append(f"One row per {per}, showing {columns}.")
    elif _aggregates_of(select):
        sentences.append(f"A single row, showing {columns}.")
    else:
        sentences.append(f"One row per row of {_sources(select)}, showing {columns}.")
    rows = (
        f"Rows come from {_sources(select)}" if group is not None or _aggregates_of(select) else ""
    )
    where = select.args.get("where")
    if where is not None:
        rows = (
            f"{rows}, only where {condition(where.this)}"
            if rows
            else f"Only rows where {condition(where.this)}"
        )
    if rows:
        sentences.append(rows + ".")
    having = select.args.get("having")
    if having is not None:
        sentences.append(f"Groups are kept only where {condition(having.this)}.")
    qualify = select.args.get("qualify")
    if qualify is not None:
        sentences.append(f"Rows are kept only where {condition(qualify.this)}.")
    distinct = select.args.get("distinct")
    if distinct is not None:
        on = distinct.args.get("on")
        sentences.append(
            f"Only the first row for each {_join_words([code(e) for e in on.expressions])}."
            if on is not None
            else "Repeated rows are shown once."
        )
    order = select.args.get("order")
    if order is not None:
        sentences.append(f"Sorted by {_ordering(order.expressions)}.")
    limit = _limit_words(select)
    if limit:
        sentences.append(limit)
    return " ".join(sentences)


def _number(node: exp.Expression | None) -> str | None:
    if node is None:
        return None
    value = node.expression if isinstance(node, (exp.Limit, exp.Offset)) else node
    return value.sql(dialect="duckdb") if value is not None else None


def _rows(n: str) -> str:
    return "row" if n == "1" else f"{n} rows"


def _limit_words(select: exp.Expression) -> str | None:
    limit = _number(select.args.get("limit"))
    offset = _number(select.args.get("offset"))
    if limit and offset:
        return f"Skip the first {_rows(offset)}, then keep {limit}."
    if limit:
        return f"Keep the first {_rows(limit)}."
    if offset:
        return f"Skip the first {_rows(offset)}."
    return None


_SET_WORDS = {
    (exp.Union, True): "combined, repeated rows shown once",
    (exp.Union, False): "combined, repeats kept",
    (exp.Intersect, True): "only rows found in both",
    (exp.Intersect, False): "only rows found in both, as many times as in both",
    (exp.Except, True): "rows of the first part not found in the second",
    (exp.Except, False): "rows of the first part, minus as many copies as the second has",
}


def query_summary(node: exp.Expression) -> str:
    if isinstance(node, exp.Subquery):
        return query_summary(node.this)
    if isinstance(node, exp.SetOperation):
        distinct = bool(node.args.get("distinct"))
        how = next(
            (w for (k, d), w in _SET_WORDS.items() if isinstance(node, k) and d == distinct), ""
        )
        text = (
            f"Two parts, {how}. First part: {query_summary(node.this)} "
            f"Second part: {query_summary(node.expression)}"
        )
        order = node.args.get("order")
        if order is not None:
            text += f" Sorted by {_ordering(order.expressions)}."
        limit = _limit_words(node)
        if limit:
            text += f" {limit}"
        return text
    if isinstance(node, exp.Select):
        return select_summary(node)
    return code(node)


def _recursive_summary(cte: exp.CTE) -> str:
    body = cte.this
    if isinstance(body, exp.Union):
        return (
            f"Starts with: {query_summary(body.this)} Then, round after round, adds: "
            f"{query_summary(body.expression)} It stops when a round adds nothing"
            + (" (repeated rows are dropped)." if body.args.get("distinct") else ".")
        )
    return query_summary(body)


def query_meaning(
    sql: str, strict: bool = False, schema: Schema | None = None
) -> dict[str, Any] | None:
    """{summary, parts: [{name, text}]}: the query's result and each CTE's table.
    `strict` (tests) lets a wording bug raise instead of leaving the text out."""
    try:
        tree = sqlglot.parse_one(sql, read="duckdb")
        token = _owners.set(owners(tree, schema))
        try:
            return _query_meaning(tree)
        finally:
            _owners.reset(token)
    except Exception:  # noqa: BLE001 - a wording bug must never break the steps
        if strict:
            raise
        return None


def values_list(cte: exp.CTE) -> str | None:
    """A CTE that is a VALUES list: 'A fixed list of 5 rows (`segment`, `sort_key`).'"""
    body = cte.this
    if isinstance(body, exp.Select) and isinstance(body.expressions[0], exp.Star):
        from_ = body.args.get("from_")
        body = from_.this if from_ is not None else body
    if not isinstance(body, exp.Values):
        return None
    names = [c.name for c in cte.args["alias"].columns or []] or [
        c.name for c in (body.args.get("alias") and body.args["alias"].columns) or []
    ]
    n = len(body.expressions)
    columns = f" ({', '.join(code(c) for c in names)})" if names else ""
    return f"A fixed list of {n} row{'s' if n != 1 else ''}{columns}."


def _query_meaning(tree: exp.Expression) -> dict[str, Any]:
    parts = []
    with_ = tree.args.get("with_")
    if with_ is not None:
        recursive = bool(with_.args.get("recursive"))
        for cte in with_.expressions:
            reads_itself = recursive and any(
                t.name.lower() == cte.alias.lower() for t in cte.this.find_all(exp.Table)
            )
            text = values_list(cte) or (
                _recursive_summary(cte) if reads_itself else query_summary(cte.this)
            )
            parts.append({"name": cte.alias, "text": text})
    return {"summary": query_summary(tree), "parts": parts}


# ---------- Steps ----------

_SET_STEP = {
    (exp.Union, True): "Combine the rows of both parts; repeated rows are shown once.",
    (exp.Union, False): "Combine the rows of both parts, repeats kept.",
    (exp.Intersect, True): "Keep the rows found in both parts, once each.",
    (exp.Intersect, False): "Keep the rows found in both parts, as many times as in both.",
    (exp.Except, True): "Keep the rows of the first part that the second part does not have.",
    (exp.Except, False): "Keep the rows of the first part, minus one copy per copy in the second.",
}


def _unique(items: Any) -> list[str]:
    out: list[str] = []
    for item in items:
        if item not in out:
            out.append(item)
    return out


def _step_sentence(select: exp.Expression, step: Any, joins: int, windows: int) -> str | None:
    kind = step.kind
    if isinstance(select, exp.SetOperation) and kind in ("setop", "iterations"):
        if kind == "iterations":
            return (
                "Run the recursive part again and again on the rows the last round added, "
                "until a round adds nothing."
            )
        distinct = bool(select.args.get("distinct"))
        return next(
            (w for (k, d), w in _SET_STEP.items() if isinstance(select, k) and d == distinct),
            None,
        )
    if kind == "per_row":
        label = (step.detail or {}).get("subquery") or "the subquery"
        if isinstance(select, exp.Exists):
            return f"Run {label} once for each row: is there a row in {_rows_of(select.this)}?"
        return f"Run {label} once for each row: {subquery_words(select)}."
    if isinstance(select, exp.SetOperation) and kind in ("order", "limit"):
        if kind == "order" and select.args.get("order"):
            return f"Sort the combined rows by {_ordering(select.args['order'].expressions)}."
        return _limit_words(select) if kind == "limit" else None
    if not isinstance(select, exp.Select):
        return None
    args = select.args
    if kind == "group" and not args.get("group"):
        aggs = _join_words(_unique(_aggregate(a) or code(a) for a in _aggregates_of(select)))
        return f"Work out {aggs} over all the rows (one group)." if aggs else None
    if kind == "from":
        from_ = args.get("from_")
        if from_ is None:
            return None
        source = (step.detail or {}).get("cte_source")
        made = " (made by its WITH query)" if source and isinstance(from_.this, exp.Table) else ""
        if isinstance(from_.this, exp.Values):
            return f"Start from {_table(from_.this)}."
        return f"Start from the rows of {_table(from_.this)}{made}."
    if kind == "join":
        all_joins = args.get("joins") or []
        return join_words(all_joins[joins]) if joins < len(all_joins) else None
    if kind == "where" and args.get("where"):
        return f"Keep the rows where {condition(args['where'].this)}."
    if kind == "group" and args.get("group"):
        group = args["group"]
        keys = _join_words([code(k) for k in group.expressions])
        per = keys or "combination of the plain columns"
        aggs = _unique(_aggregate(a) or code(a) for a in _aggregates_of(select))
        tail = f"; for each group work out {_join_words(aggs)}" if aggs else ""
        return f"Make one group per {per}{tail}."
    if kind == "having" and args.get("having"):
        return f"Keep the groups where {condition(args['having'].this)}."
    if kind == "window":
        groups = group_windows(find_windows(select))
        if windows < len(groups):
            fns = [_window(fn.node) for fn in groups[windows].functions]
            return f"Work out {_join_words(fns)}."
        return None
    if kind == "qualify" and args.get("qualify"):
        return f"Keep the rows where {condition(args['qualify'].this)}."
    if kind == "select":
        return f"Show {_join_words([column_words(e) for e in select.expressions])}."
    if kind == "distinct" and args.get("distinct"):
        on = args["distinct"].args.get("on")
        if on is not None:
            keys = _join_words([code(e) for e in on.expressions])
            return f"Keep only the first row for each {keys}."
        return "Drop repeated rows: each different row is kept once."
    if kind == "order" and args.get("order"):
        return f"Sort by {_ordering(args['order'].expressions)}."
    if kind == "limit":
        return _limit_words(select)
    return None


def schema_of(engine: Any) -> Schema:
    """The loaded tables' columns, for telling which table a column comes from."""
    return {t: {c: "VARCHAR" for c in engine.columns_of(t)} for t in engine.table_names()}


def add_meanings(
    sql: str, steps: list[Any], strict: bool = False, schema: Schema | None = None
) -> None:
    """Set each step's `meaning`: one sentence about what it does to the rows."""
    try:
        tree = sqlglot.parse_one(sql, read="duckdb")
    except SqlglotError:
        return
    token = _owners.set(owners(tree, schema))
    try:
        _add_meanings(tree, steps, strict)
    finally:
        _owners.reset(token)


def _add_meanings(tree: exp.Expression, steps: list[Any], strict: bool) -> None:
    joins: dict[tuple, int] = {}
    windows: dict[tuple, int] = {}
    for step in steps:
        path = getattr(step, "_path", None)
        node = resolve(tree, path) if path is not None else None
        if node is None:
            continue
        j = joins.get(path, 0)
        w = windows.get(path, 0)
        try:
            step.meaning = _step_sentence(node, step, j, w)
        except Exception:  # noqa: BLE001 - a wording bug must never break the steps
            if strict:
                raise
            step.meaning = None
        if step.kind == "join":
            joins[path] = j + 1
        if step.kind == "window":
            windows[path] = w + 1
