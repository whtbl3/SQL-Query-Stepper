"""What the query means, in plain words (spec 028), in Vietnamese (spec 049) and English
(spec 057): every phrase is written once in both with `t(vi, en)`.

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
from sqlstepper.i18n import t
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
            return t(
                f"`{node.sql(dialect='duckdb')}` của `{owner}`",
                f"`{owner}`.`{node.sql(dialect='duckdb')}`",
            )
    text = node if isinstance(node, str) else node.sql(dialect="duckdb")
    return f"`{text}`"


def _join_words(items: list[str], last: str | None = None) -> str:
    last = last or t("và", "and")
    if len(items) <= 1:
        return "".join(items)
    return f"{', '.join(items[:-1])} {last} {items[-1]}"


# ---------- Expressions ----------

_COMPARE = {
    exp.EQ: ("bằng", "equals"),
    exp.NEQ: ("khác", "is not"),
    exp.GT: ("lớn hơn", "is greater than"),
    exp.GTE: ("lớn hơn hoặc bằng", "is at least"),
    exp.LT: ("nhỏ hơn", "is less than"),
    exp.LTE: ("nhỏ hơn hoặc bằng", "is at most"),
    exp.NullSafeEQ: ("giống", "is the same as"),
    exp.NullSafeNEQ: ("không giống", "is not the same as"),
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
        return t(f"giá trị của ({subquery_words(node)})", f"the value of ({subquery_words(node)})")
    return code(node)


def _aggregate(node: exp.Expression) -> str | None:
    """COUNT(*) → số dòng, SUM(x) → tổng `x`, …"""
    if isinstance(node, exp.Count):
        arg = node.this
        if arg is None or isinstance(arg, exp.Star):
            return t("số dòng", "the number of rows")
        if isinstance(arg, exp.Distinct):
            values = _join_words([code(e) for e in arg.expressions])
            return t(f"số giá trị khác nhau của {values}", f"the number of distinct {values}")
        return t(f"số dòng có {code(arg)}", f"the number of rows with {code(arg)}")
    words = {
        exp.Sum: t("tổng {}", "the total {}"),
        exp.Avg: t("trung bình {}", "the average {}"),
        exp.Min: t("{} nhỏ nhất", "the smallest {}"),
        exp.Max: t("{} lớn nhất", "the largest {}"),
    }
    for kind, word in words.items():
        if isinstance(node, kind):
            arg = node.this
            if isinstance(arg, exp.Distinct):
                values = _join_words([code(e) for e in arg.expressions])
                return word.format(
                    t(f"các giá trị khác nhau của {values}", f"of the distinct {values}")
                )
            return word.format(code(arg))
    return None


def _like(node: exp.Expression, pattern: exp.Expression, case: str) -> str:
    target = _value(node)
    if isinstance(pattern, exp.Literal) and pattern.is_string:
        p = pattern.this
        inner = p.strip("%")
        if "%" not in inner and "_" not in inner and inner:
            if p.startswith("%") and p.endswith("%") and len(p) > 1:
                return t(f"{target} chứa '{inner}'{case}", f"{target} contains '{inner}'{case}")
            if p.endswith("%") and not p.startswith("%"):
                return t(
                    f"{target} bắt đầu bằng '{inner}'{case}",
                    f"{target} starts with '{inner}'{case}",
                )
            if p.startswith("%") and not p.endswith("%"):
                return t(
                    f"{target} kết thúc bằng '{inner}'{case}", f"{target} ends with '{inner}'{case}"
                )
    return t(
        f"{target} khớp mẫu {_value(pattern)}{case}",
        f"{target} matches the pattern {_value(pattern)}{case}",
    )


def condition(node: exp.Expression, nested: bool = False) -> str:
    """A condition in words."""
    if isinstance(node, exp.Paren):
        return condition(node.this, nested)
    if isinstance(node, exp.And):
        text = f"{condition(node.left, True)} {t('và', 'and')} {condition(node.right, True)}"
        return text
    if isinstance(node, exp.Or):
        text = f"{condition(node.left, True)} {t('hoặc', 'or')} {condition(node.right, True)}"
        return f"({text})" if nested else text
    if isinstance(node, exp.Not):
        inner = node.this.unnest() if isinstance(node.this, exp.Paren) else node.this
        if isinstance(inner, exp.Is):
            return t(f"{_value(inner.this)} có giá trị", f"{_value(inner.this)} has a value")
        if isinstance(inner, exp.In):
            return _in(inner, negated=True)
        if isinstance(inner, exp.Exists):
            return t(
                f"không có dòng nào trong {_rows_of(inner.this)}",
                f"no row in {_rows_of(inner.this)}",
            )
        if isinstance(inner, exp.Like):
            return t("không: ", "not: ") + _like(inner.this, inner.expression, "")
        if isinstance(inner, exp.Between):
            low, high = _value(inner.args["low"]), _value(inner.args["high"])
            return t(
                f"{_value(inner.this)} không nằm trong khoảng {low} đến {high}",
                f"{_value(inner.this)} is not between {low} and {high}",
            )
        return t(f"không phải ({condition(inner)})", f"not ({condition(inner)})")
    for kind, (vi, en) in _COMPARE.items():
        if isinstance(node, kind):
            return f"{_value(node.left)} {t(vi, en)} {_compared(node.right)}"
    if isinstance(node, exp.Is):
        if isinstance(node.expression, exp.Null):
            return t(f"{_value(node.this)} là NULL", f"{_value(node.this)} is NULL")
        return t(
            f"{_value(node.this)} là {_value(node.expression)}",
            f"{_value(node.this)} is {_value(node.expression)}",
        )
    if isinstance(node, exp.In):
        return _in(node, negated=False)
    if isinstance(node, exp.Exists):
        return t(f"có dòng trong {_rows_of(node.this)}", f"a row exists in {_rows_of(node.this)}")
    if isinstance(node, exp.Like):
        return _like(node.this, node.expression, "")
    if isinstance(node, exp.ILike):
        return _like(
            node.this, node.expression, t(" (không phân biệt hoa thường)", " (ignoring case)")
        )
    if isinstance(node, exp.Between):
        low, high = _value(node.args["low"]), _value(node.args["high"])
        return t(
            f"{_value(node.this)} nằm trong khoảng {low} đến {high}",
            f"{_value(node.this)} is between {low} and {high}",
        )
    if isinstance(node, (exp.Column, exp.Boolean)):
        return t(f"{_value(node)} là TRUE", f"{_value(node)} is TRUE")
    return code(node)


def _compared(node: exp.Expression) -> str:
    """The right side of a comparison: ANY / ALL of a subquery, or a value."""
    if isinstance(node, exp.Any):
        inner = subquery_words(node.this)
        return t(f"bất kỳ giá trị nào trong ({inner})", f"any value in ({inner})")
    if isinstance(node, exp.All):
        inner = subquery_words(node.this)
        return t(f"mọi giá trị trong ({inner})", f"every value in ({inner})")
    return _value(node)


def _in(node: exp.In, negated: bool) -> str:
    word = t("không thuộc", "is not in") if negated else t("thuộc", "is in")
    query = node.args.get("query")
    if query is not None:
        return f"{_value(node.this)} {word} ({subquery_words(query)})"
    return f"{_value(node.this)} {word} {', '.join(_value(e) for e in node.expressions)}"


# ---------- Output columns ----------


def _window_fn(fn: exp.Expression) -> str:
    """A window function without its OVER: a row number, the previous `x`, …"""
    names = {
        exp.RowNumber: t("số thứ tự dòng", "a row number"),
        exp.Rank: t(
            "thứ hạng (bằng nhau thì chung hạng, hạng sau bị bỏ qua)",
            "a rank (ties share a rank, and the next ranks are skipped)",
        ),
        exp.DenseRank: t(
            "thứ hạng (bằng nhau thì chung hạng, không bỏ hạng nào)",
            "a rank (ties share a rank, and no rank is skipped)",
        ),
        exp.PercentRank: t("thứ hạng theo phần trăm", "a percent rank"),
        exp.CumeDist: t("tỉ lệ tích lũy", "a cumulative share"),
        exp.Ntile: t("số thứ tự nhóm", "a bucket number"),
    }
    for kind, word in names.items():
        if isinstance(fn, kind):
            return word
    if isinstance(fn, exp.Lag):
        return t(f"{code(fn.this)} của dòng trước", f"the previous row's {code(fn.this)}")
    if isinstance(fn, exp.Lead):
        return t(f"{code(fn.this)} của dòng sau", f"the next row's {code(fn.this)}")
    if isinstance(fn, exp.FirstValue):
        return t(f"{code(fn.this)} đầu tiên", f"the first {code(fn.this)}")
    if isinstance(fn, exp.LastValue):
        return t(f"{code(fn.this)} cuối cùng", f"the last {code(fn.this)}")
    return _aggregate(fn) or code(fn)


def _over(window: exp.Window) -> str:
    parts = []
    partition = window.args.get("partition_by") or []
    if partition:
        keys = _join_words([code(p) for p in partition])
        parts.append(t(f"theo từng {keys}", f"per {keys}"))
    order = window.args.get("order")
    if order is not None:
        keys = _ordering(order.expressions)
        parts.append(t(f"theo thứ tự {keys}", f"in order of {keys}"))
    return " ".join(parts)


def _window(window: exp.Window) -> str:
    fn = window.this
    words = _window_fn(fn)
    if _aggregate(fn) and window.args.get("order") is not None:
        words = t(f"{words} lũy kế", f"the running {words.removeprefix('the ')}")
    over = _over(window)
    return f"{words} {over}".strip()


def case_words(node: exp.Case) -> str:
    """'Champions' khi `r_score` bằng 3 và …, 'Loyal' khi …, ngược lại 'Lost'."""
    subject = node.this
    parts = []
    for when in node.args.get("ifs") or []:
        test = when.this
        if subject is not None:
            test = exp.EQ(this=subject.copy(), expression=test.copy())
        parts.append(f"{_value(when.args['true'])} {t('khi', 'when')} {condition(test)}")
    default = node.args.get("default")
    if default is not None:
        parts.append(t(f"ngược lại {_value(default)}", f"otherwise {_value(default)}"))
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
        return t(
            f"{expression_words(plain)} (0 nếu không có)", f"{expression_words(plain)} (0 if none)"
        )
    if isinstance(node, exp.Case):
        return case_words(node)
    if isinstance(node, exp.Window):
        return _window(node)
    found = share(node)
    if found:
        part, percent = found
        words = expression_words(strip_default(part))
        return t(
            f"{words} tính theo tỉ lệ trên tổng chung{', theo phần trăm' if percent else ''}",
            f"{words} as a share of the overall total{', in percent' if percent else ''}",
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
        return t("mọi cột", "every column")
    if isinstance(node, exp.Column) and isinstance(node.this, exp.Star):
        return t(f"mọi cột của {code(node.table)}", f"every column of {code(node.table)}")
    if isinstance(node, exp.Case) and alias:
        return f"{code(alias)} ({case_words(node)})"
    words = expression_words(node)
    return (
        t(f"{words} (đặt tên {code(alias)})", f"{words} (named {code(alias)})") if alias else words
    )


def _ordering(ordered: list[exp.Expression]) -> str:
    items = []
    for o in ordered:
        if isinstance(o, exp.Ordered):
            item = _value(o.this)
            if o.args.get("desc"):
                item += t(" giảm dần", " descending")
        else:
            item = _value(o)
        items.append(item)
    return t(", rồi ", ", then ").join(items)


# ---------- Sources ----------


def _table(node: exp.Expression | None) -> str:
    """A source as named in FROM / JOIN: `orders` (as `o`), a subquery, a list of values."""
    if node is None:
        return t("không gì", "nothing")
    alias = node.alias if node.alias else None
    if isinstance(node, exp.Table):
        name = code(node.name)
        if alias and alias != node.name:
            return t(f"{name} (đặt tên {code(alias)})", f"{name} (as {code(alias)})")
        return name
    if isinstance(node, exp.Subquery):
        inner = subquery_words(node.this)
        return (
            t(f"{code(alias)}, tức là ({inner})", f"{code(alias)}, that is ({inner})")
            if alias
            else f"({inner})"
        )
    if isinstance(node, exp.Values):
        n = len(node.expressions)
        named = (
            t(f" (đặt tên {code(alias)})", f" (as {code(alias)})")
            if alias and alias != "_values"
            else ""
        )
        return t(f"một danh sách cố định {n} dòng{named}", f"a fixed list of {n} rows{named}")
    return code(node)


def _short(node: exp.Expression) -> str:
    """A source by the name the query uses for it: its alias, or its table name."""
    if node.alias:
        return code(node.alias)
    return code(node.name) if isinstance(node, exp.Table) else t("nó", "it")


def _match(join: exp.Join) -> str:
    on = join.args.get("on")
    using = join.args.get("using")
    if on is not None:
        return t(f" khi {condition(on)}", f" where {condition(on)}")
    if using:
        keys = _join_words([code(u) for u in using])
        return t(f" khi {keys} giống nhau ở hai bên", f" where {keys} is the same on both sides")
    return ""


def join_words(join: exp.Join) -> str:
    table = _table(join.this)
    side = (join.side or "").upper()
    kind = (join.kind or "").upper()
    on = join.args.get("on")
    using = join.args.get("using")
    if kind == "CROSS" or (on is None and not using):
        return t(
            f"Ghép mỗi dòng với mọi dòng của {table} (mọi tổ hợp).",
            f"Pairs every row with every row of {table} (every combination).",
        )
    match = _match(join)
    if side == "LEFT":
        return t(
            f"Ghép mỗi dòng với các dòng của {table}{match}; dòng không có dòng khớp vẫn được "
            f"giữ, với NULL ở các cột của {_short(join.this)}.",
            f"Pairs each row with the rows of {table}{match}; a row with no match is kept, "
            f"with NULL in the columns of {_short(join.this)}.",
        )
    if side == "RIGHT":
        return t(
            f"Ghép mỗi dòng của {table} với các dòng đến giờ{match}; dòng của "
            f"{_short(join.this)} không có dòng khớp vẫn được giữ, với NULL ở các cột còn lại.",
            f"Pairs each row of {table} with the rows so far{match}; a row of "
            f"{_short(join.this)} with no match is kept, with NULL in the other columns.",
        )
    if side == "FULL":
        return t(
            f"Ghép các dòng với các dòng của {table}{match}; dòng không có dòng khớp ở bên nào "
            "cũng được giữ, với NULL ở các cột của bên kia.",
            f"Pairs the rows with the rows of {table}{match}; a row with no match on either "
            "side is kept, with NULL in the other side's columns.",
        )
    return t(
        f"Ghép mỗi dòng với các dòng của {table}{match}; dòng không có dòng khớp bị bỏ.",
        f"Pairs each row with the rows of {table}{match}; a row with no match is dropped.",
    )


# ---------- Whole queries ----------


def _sources(select: exp.Select) -> str:
    from_ = select.args.get("from_")
    first = _table(from_.this) if from_ is not None else t("không gì", "nothing")
    joins = select.args.get("joins") or []
    if not joins:
        return first
    others = _join_words([_table(j.this) for j in joins])
    return t(f"{first} ghép với {others}", f"{first} joined with {others}")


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
    """A subquery in a few words: `customer_id` của `orders` khi …"""
    if isinstance(node, exp.Subquery):
        node = node.this
    if not isinstance(node, exp.Select):
        return code(node)
    columns = _join_words([column_words(e) for e in node.expressions])
    text = t(f"{columns} của {_sources(node)}", f"{columns} of {_sources(node)}")
    where = node.args.get("where")
    if where is not None:
        text += t(f" khi {condition(where.this)}", f" where {condition(where.this)}")
    group = node.args.get("group")
    if group is not None and group.expressions:
        keys = _join_words([code(e) for e in group.expressions])
        text += t(f", theo từng {keys}", f", per {keys}")
    return text


def _rows_of(node: exp.Expression) -> str:
    """The rows an EXISTS looks for (its SELECT list does not matter): `t` where …"""
    if isinstance(node, exp.Subquery):
        node = node.this
    if not isinstance(node, exp.Select):
        return code(node)
    where = node.args.get("where")
    return _sources(node) + (
        t(f" khi {condition(where.this)}", f" where {condition(where.this)}")
        if where is not None
        else ""
    )


def select_summary(select: exp.Select) -> str:
    """What one SELECT returns, in a few short sentences."""
    group = select.args.get("group")
    keys = list(group.expressions) if group is not None else []
    columns = _join_words([column_words(e) for e in select.expressions])
    sentences = []
    if group is not None and (keys or group.args.get("all")):
        per = (
            _join_words([code(k) for k in keys])
            if keys
            else t("tổ hợp các cột thường", "combination of the plain columns")
        )
        sentences.append(
            t(f"Một dòng cho mỗi {per}, hiện {columns}.", f"One row per {per}, showing {columns}.")
        )
    elif _aggregates_of(select):
        sentences.append(
            t(f"Một dòng duy nhất, hiện {columns}.", f"A single row, showing {columns}.")
        )
    else:
        sources = _sources(select)
        sentences.append(
            t(
                f"Một dòng cho mỗi dòng của {sources}, hiện {columns}.",
                f"One row per row of {sources}, showing {columns}.",
            )
        )
    rows = (
        t(f"Các dòng lấy từ {_sources(select)}", f"The rows come from {_sources(select)}")
        if group is not None or _aggregates_of(select)
        else ""
    )
    where = select.args.get("where")
    if where is not None:
        test = condition(where.this)
        rows = (
            t(f"{rows}, chỉ những dòng mà {test}", f"{rows}, only those where {test}")
            if rows
            else t(f"Chỉ những dòng mà {test}", f"Only the rows where {test}")
        )
    if rows:
        sentences.append(rows + ".")
    having = select.args.get("having")
    if having is not None:
        test = condition(having.this)
        sentences.append(
            t(f"Chỉ giữ những nhóm mà {test}.", f"Only the groups where {test} are kept.")
        )
    qualify = select.args.get("qualify")
    if qualify is not None:
        test = condition(qualify.this)
        sentences.append(
            t(f"Chỉ giữ những dòng mà {test}.", f"Only the rows where {test} are kept.")
        )
    distinct = select.args.get("distinct")
    if distinct is not None:
        on = distinct.args.get("on")
        keys = _join_words([code(e) for e in on.expressions]) if on is not None else ""
        sentences.append(
            t(f"Chỉ dòng đầu tiên cho mỗi {keys}.", f"Only the first row per {keys}.")
            if on is not None
            else t("Dòng trùng chỉ hiện một lần.", "Duplicate rows show once.")
        )
    order = select.args.get("order")
    if order is not None:
        keys = _ordering(order.expressions)
        sentences.append(t(f"Sắp xếp theo {keys}.", f"Sorted by {keys}."))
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
    if n == "1":
        return t("dòng đầu", "the first row")
    return t(f"{n} dòng đầu", f"the first {n} rows")


def _limit_words(select: exp.Expression) -> str | None:
    limit = _number(select.args.get("limit"))
    offset = _number(select.args.get("offset"))
    if limit and offset:
        return t(
            f"Bỏ qua {_rows(offset)}, rồi giữ {limit} dòng.",
            f"Skips {_rows(offset)}, then keeps {limit} rows.",
        )
    if limit:
        return t(f"Giữ {_rows(limit)}.", f"Keeps {_rows(limit)}.")
    if offset:
        return t(f"Bỏ qua {_rows(offset)}.", f"Skips {_rows(offset)}.")
    return None


_SET_WORDS = {
    (exp.Union, True): ("gộp lại, dòng trùng chỉ hiện một lần", "combined, duplicates shown once"),
    (exp.Union, False): ("gộp lại, giữ cả dòng trùng", "combined, duplicates kept"),
    (exp.Intersect, True): ("chỉ những dòng có ở cả hai", "only the rows in both"),
    (exp.Intersect, False): (
        "chỉ những dòng có ở cả hai, với số lần có ở cả hai",
        "only the rows in both, as many times as both have them",
    ),
    (exp.Except, True): (
        "những dòng của phần đầu không có ở phần sau",
        "the first part's rows that the second does not have",
    ),
    (exp.Except, False): (
        "những dòng của phần đầu, bớt đi số bản có ở phần sau",
        "the first part's rows, less the copies the second has",
    ),
}


def query_summary(node: exp.Expression) -> str:
    if isinstance(node, exp.Subquery):
        return query_summary(node.this)
    if isinstance(node, exp.SetOperation):
        distinct = bool(node.args.get("distinct"))
        how = next(
            (t(*w) for (k, d), w in _SET_WORDS.items() if isinstance(node, k) and d == distinct),
            "",
        )
        first, second = query_summary(node.this), query_summary(node.expression)
        text = t(
            f"Hai phần, {how}. Phần đầu: {first} Phần sau: {second}",
            f"Two parts, {how}. First part: {first} Second part: {second}",
        )
        order = node.args.get("order")
        if order is not None:
            keys = _ordering(order.expressions)
            text += t(f" Sắp xếp theo {keys}.", f" Sorted by {keys}.")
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
        start, step = query_summary(body.this), query_summary(body.expression)
        dropped = body.args.get("distinct")
        return t(
            f"Bắt đầu với: {start} Sau đó, mỗi vòng thêm: {step} Dừng khi một vòng không thêm "
            "được gì" + (" (dòng trùng bị bỏ)." if dropped else "."),
            f"Starts with: {start} Then each round adds: {step} Stops when a round adds nothing"
            + (" (duplicates dropped)." if dropped else "."),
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
    """A CTE that is a VALUES list: 'Một danh sách cố định 5 dòng (`segment`, `sort_key`).'"""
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
    return t(f"Một danh sách cố định {n} dòng{columns}.", f"A fixed list of {n} rows{columns}.")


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
    (exp.Union, True): (
        "Gộp các dòng của hai phần; dòng trùng chỉ hiện một lần.",
        "Combines the rows of both parts; duplicates show once.",
    ),
    (exp.Union, False): (
        "Gộp các dòng của hai phần, giữ cả dòng trùng.",
        "Combines the rows of both parts, keeping duplicates.",
    ),
    (exp.Intersect, True): (
        "Giữ những dòng có ở cả hai phần, mỗi dòng một lần.",
        "Keeps the rows both parts have, each once.",
    ),
    (exp.Intersect, False): (
        "Giữ những dòng có ở cả hai phần, với số lần có ở cả hai.",
        "Keeps the rows both parts have, as many times as both have them.",
    ),
    (exp.Except, True): (
        "Giữ những dòng của phần đầu mà phần sau không có.",
        "Keeps the first part's rows that the second does not have.",
    ),
    (exp.Except, False): (
        "Giữ những dòng của phần đầu, bớt một bản cho mỗi bản có ở phần sau.",
        "Keeps the first part's rows, one copy fewer for each the second has.",
    ),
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
            return t(
                "Chạy lại phần đệ quy trên các dòng mà vòng trước vừa thêm, "
                "cho tới khi một vòng không thêm được gì.",
                "Runs the recursive part again on the rows the last round added, "
                "until a round adds nothing.",
            )
        distinct = bool(select.args.get("distinct"))
        return next(
            (t(*w) for (k, d), w in _SET_STEP.items() if isinstance(select, k) and d == distinct),
            None,
        )
    if kind == "per_row":
        label = (step.detail or {}).get("subquery") or t("truy vấn con", "the subquery")
        if isinstance(select, exp.Exists):
            rows = _rows_of(select.this)
            return t(
                f"Chạy {label} một lần cho mỗi dòng: có dòng nào trong {rows} không?",
                f"Runs {label} once per row: is there a row in {rows}?",
            )
        words = subquery_words(select)
        return t(
            f"Chạy {label} một lần cho mỗi dòng: {words}.", f"Runs {label} once per row: {words}."
        )
    if isinstance(select, exp.SetOperation) and kind in ("order", "limit"):
        if kind == "order" and select.args.get("order"):
            keys = _ordering(select.args["order"].expressions)
            return t(f"Sắp xếp các dòng đã gộp theo {keys}.", f"Sorts the combined rows by {keys}.")
        return _limit_words(select) if kind == "limit" else None
    if not isinstance(select, exp.Select):
        return None
    args = select.args
    if kind == "group" and not args.get("group"):
        aggs = _join_words(_unique(_aggregate(a) or code(a) for a in _aggregates_of(select)))
        return (
            t(
                f"Tính {aggs} trên mọi dòng (một nhóm).",
                f"Computes {aggs} over every row (one group).",
            )
            if aggs
            else None
        )
    if kind == "from":
        from_ = args.get("from_")
        if from_ is None:
            return None
        source = (step.detail or {}).get("cte_source")
        table = isinstance(from_.this, exp.Table)
        made = t(" (do câu WITH của nó tạo ra)", " (made by its WITH)") if source and table else ""
        if isinstance(from_.this, exp.Values):
            return t(f"Bắt đầu từ {_table(from_.this)}.", f"Starts from {_table(from_.this)}.")
        return t(
            f"Bắt đầu từ các dòng của {_table(from_.this)}{made}.",
            f"Starts from the rows of {_table(from_.this)}{made}.",
        )
    if kind == "join":
        all_joins = args.get("joins") or []
        return join_words(all_joins[joins]) if joins < len(all_joins) else None
    if kind == "where" and args.get("where"):
        test = condition(args["where"].this)
        return t(f"Giữ những dòng mà {test}.", f"Keeps the rows where {test}.")
    if kind == "group" and args.get("group"):
        group = args["group"]
        keys = _join_words([code(k) for k in group.expressions])
        per = keys or t("tổ hợp các cột thường", "combination of the plain columns")
        aggs = _unique(_aggregate(a) or code(a) for a in _aggregates_of(select))
        computed = _join_words(aggs)
        tail = (
            t(f"; với mỗi nhóm, tính {computed}", f"; for each group, computes {computed}")
            if aggs
            else ""
        )
        return t(f"Tạo một nhóm cho mỗi {per}{tail}.", f"Makes one group per {per}{tail}.")
    if kind == "having" and args.get("having"):
        test = condition(args["having"].this)
        return t(f"Giữ những nhóm mà {test}.", f"Keeps the groups where {test}.")
    if kind == "window":
        groups = group_windows(find_windows(select))
        if windows < len(groups):
            fns = [_window(fn.node) for fn in groups[windows].functions]
            return t(f"Tính {_join_words(fns)}.", f"Computes {_join_words(fns)}.")
        return None
    if kind == "qualify" and args.get("qualify"):
        test = condition(args["qualify"].this)
        return t(f"Giữ những dòng mà {test}.", f"Keeps the rows where {test}.")
    if kind == "select":
        shown = _join_words([column_words(e) for e in select.expressions])
        return t(f"Hiện {shown}.", f"Shows {shown}.")
    if kind == "distinct" and args.get("distinct"):
        on = args["distinct"].args.get("on")
        if on is not None:
            keys = _join_words([code(e) for e in on.expressions])
            return t(
                f"Chỉ giữ dòng đầu tiên cho mỗi {keys}.", f"Keeps only the first row per {keys}."
            )
        return t(
            "Bỏ dòng trùng: mỗi dòng khác nhau được giữ một lần.",
            "Drops duplicates: each distinct row is kept once.",
        )
    if kind == "order" and args.get("order"):
        keys = _ordering(args["order"].expressions)
        return t(f"Sắp xếp theo {keys}.", f"Sorts by {keys}.")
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
