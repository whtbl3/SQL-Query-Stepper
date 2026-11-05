"""What the query means, in plain words (spec 028), in Vietnamese (spec 049).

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
            return f"`{node.sql(dialect='duckdb')}` của `{owner}`"
    text = node if isinstance(node, str) else node.sql(dialect="duckdb")
    return f"`{text}`"


def _join_words(items: list[str], last: str = "và") -> str:
    if len(items) <= 1:
        return "".join(items)
    return f"{', '.join(items[:-1])} {last} {items[-1]}"


# ---------- Expressions ----------

_COMPARE = {
    exp.EQ: "bằng",
    exp.NEQ: "khác",
    exp.GT: "lớn hơn",
    exp.GTE: "lớn hơn hoặc bằng",
    exp.LT: "nhỏ hơn",
    exp.LTE: "nhỏ hơn hoặc bằng",
    exp.NullSafeEQ: "giống",
    exp.NullSafeNEQ: "không giống",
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
        return f"giá trị của ({subquery_words(node)})"
    return code(node)


def _aggregate(node: exp.Expression) -> str | None:
    """COUNT(*) → số dòng, SUM(x) → tổng `x`, …"""
    if isinstance(node, exp.Count):
        arg = node.this
        if arg is None or isinstance(arg, exp.Star):
            return "số dòng"
        if isinstance(arg, exp.Distinct):
            return f"số giá trị khác nhau của {_join_words([code(e) for e in arg.expressions])}"
        return f"số dòng có {code(arg)}"
    words = {
        exp.Sum: "tổng {}",
        exp.Avg: "trung bình {}",
        exp.Min: "{} nhỏ nhất",
        exp.Max: "{} lớn nhất",
    }
    for kind, word in words.items():
        if isinstance(node, kind):
            arg = node.this
            if isinstance(arg, exp.Distinct):
                values = _join_words([code(e) for e in arg.expressions])
                return word.format(f"các giá trị khác nhau của {values}")
            return word.format(code(arg))
    return None


def _like(node: exp.Expression, pattern: exp.Expression, case: str) -> str:
    target = _value(node)
    if isinstance(pattern, exp.Literal) and pattern.is_string:
        p = pattern.this
        inner = p.strip("%")
        if "%" not in inner and "_" not in inner and inner:
            if p.startswith("%") and p.endswith("%") and len(p) > 1:
                return f"{target} chứa '{inner}'{case}"
            if p.endswith("%") and not p.startswith("%"):
                return f"{target} bắt đầu bằng '{inner}'{case}"
            if p.startswith("%") and not p.endswith("%"):
                return f"{target} kết thúc bằng '{inner}'{case}"
    return f"{target} khớp mẫu {_value(pattern)}{case}"


def condition(node: exp.Expression, nested: bool = False) -> str:
    """A condition in words."""
    if isinstance(node, exp.Paren):
        return condition(node.this, nested)
    if isinstance(node, exp.And):
        text = f"{condition(node.left, True)} và {condition(node.right, True)}"
        return text
    if isinstance(node, exp.Or):
        text = f"{condition(node.left, True)} hoặc {condition(node.right, True)}"
        return f"({text})" if nested else text
    if isinstance(node, exp.Not):
        inner = node.this.unnest() if isinstance(node.this, exp.Paren) else node.this
        if isinstance(inner, exp.Is):
            return f"{_value(inner.this)} có giá trị"
        if isinstance(inner, exp.In):
            return _in(inner, negated=True)
        if isinstance(inner, exp.Exists):
            return f"không có dòng nào trong {_rows_of(inner.this)}"
        if isinstance(inner, exp.Like):
            return "không: " + _like(inner.this, inner.expression, "")
        if isinstance(inner, exp.Between):
            low, high = _value(inner.args["low"]), _value(inner.args["high"])
            return f"{_value(inner.this)} không nằm trong khoảng {low} đến {high}"
        return f"không phải ({condition(inner)})"
    for kind, word in _COMPARE.items():
        if isinstance(node, kind):
            return f"{_value(node.left)} {word} {_compared(node.right)}"
    if isinstance(node, exp.Is):
        if isinstance(node.expression, exp.Null):
            return f"{_value(node.this)} là NULL"
        return f"{_value(node.this)} là {_value(node.expression)}"
    if isinstance(node, exp.In):
        return _in(node, negated=False)
    if isinstance(node, exp.Exists):
        return f"có dòng trong {_rows_of(node.this)}"
    if isinstance(node, exp.Like):
        return _like(node.this, node.expression, "")
    if isinstance(node, exp.ILike):
        return _like(node.this, node.expression, " (không phân biệt hoa thường)")
    if isinstance(node, exp.Between):
        return (
            f"{_value(node.this)} nằm trong khoảng {_value(node.args['low'])} "
            f"đến {_value(node.args['high'])}"
        )
    if isinstance(node, (exp.Column, exp.Boolean)):
        return f"{_value(node)} là TRUE"
    return code(node)


def _compared(node: exp.Expression) -> str:
    """The right side of a comparison: ANY / ALL of a subquery, or a value."""
    if isinstance(node, exp.Any):
        return f"bất kỳ giá trị nào trong ({subquery_words(node.this)})"
    if isinstance(node, exp.All):
        return f"mọi giá trị trong ({subquery_words(node.this)})"
    return _value(node)


def _in(node: exp.In, negated: bool) -> str:
    word = "không thuộc" if negated else "thuộc"
    query = node.args.get("query")
    if query is not None:
        return f"{_value(node.this)} {word} ({subquery_words(query)})"
    return f"{_value(node.this)} {word} {', '.join(_value(e) for e in node.expressions)}"


# ---------- Output columns ----------


def _window_fn(fn: exp.Expression) -> str:
    """A window function without its OVER: a row number, the previous `x`, …"""
    names = {
        exp.RowNumber: "số thứ tự dòng",
        exp.Rank: "thứ hạng (bằng nhau thì chung hạng, hạng sau bị bỏ qua)",
        exp.DenseRank: "thứ hạng (bằng nhau thì chung hạng, không bỏ hạng nào)",
        exp.PercentRank: "thứ hạng theo phần trăm",
        exp.CumeDist: "tỉ lệ tích lũy",
        exp.Ntile: "số thứ tự nhóm",
    }
    for kind, word in names.items():
        if isinstance(fn, kind):
            return word
    if isinstance(fn, exp.Lag):
        return f"{code(fn.this)} của dòng trước"
    if isinstance(fn, exp.Lead):
        return f"{code(fn.this)} của dòng sau"
    if isinstance(fn, exp.FirstValue):
        return f"{code(fn.this)} đầu tiên"
    if isinstance(fn, exp.LastValue):
        return f"{code(fn.this)} cuối cùng"
    return _aggregate(fn) or code(fn)


def _over(window: exp.Window) -> str:
    parts = []
    partition = window.args.get("partition_by") or []
    if partition:
        parts.append(f"theo từng {_join_words([code(p) for p in partition])}")
    order = window.args.get("order")
    if order is not None:
        parts.append(f"theo thứ tự {_ordering(order.expressions)}")
    return " ".join(parts)


def _window(window: exp.Window) -> str:
    fn = window.this
    words = _window_fn(fn)
    if _aggregate(fn) and window.args.get("order") is not None:
        words = f"{words} lũy kế"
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
        parts.append(f"{_value(when.args['true'])} khi {condition(test)}")
    default = node.args.get("default")
    if default is not None:
        parts.append(f"ngược lại {_value(default)}")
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
        return f"{expression_words(plain)} (0 nếu không có)"
    if isinstance(node, exp.Case):
        return case_words(node)
    if isinstance(node, exp.Window):
        return _window(node)
    found = share(node)
    if found:
        part, percent = found
        return (
            f"{expression_words(strip_default(part))} tính theo tỉ lệ trên tổng chung"
            f"{', theo phần trăm' if percent else ''}"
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
        return "mọi cột"
    if isinstance(node, exp.Column) and isinstance(node.this, exp.Star):
        return f"mọi cột của {code(node.table)}"
    if isinstance(node, exp.Case) and alias:
        return f"{code(alias)} ({case_words(node)})"
    words = expression_words(node)
    return f"{words} (đặt tên {code(alias)})" if alias else words


def _ordering(ordered: list[exp.Expression]) -> str:
    items = []
    for o in ordered:
        if isinstance(o, exp.Ordered):
            item = _value(o.this)
            if o.args.get("desc"):
                item += " giảm dần"
        else:
            item = _value(o)
        items.append(item)
    return ", rồi ".join(items)


# ---------- Sources ----------


def _table(node: exp.Expression | None) -> str:
    """A source as named in FROM / JOIN: `orders` (as `o`), a subquery, a list of values."""
    if node is None:
        return "không gì"
    alias = node.alias if node.alias else None
    if isinstance(node, exp.Table):
        name = code(node.name)
        return f"{name} (đặt tên {code(alias)})" if alias and alias != node.name else name
    if isinstance(node, exp.Subquery):
        inner = subquery_words(node.this)
        return f"{code(alias)}, tức là ({inner})" if alias else f"({inner})"
    if isinstance(node, exp.Values):
        n = len(node.expressions)
        named = f" (đặt tên {code(alias)})" if alias and alias != "_values" else ""
        return f"một danh sách cố định {n} dòng{named}"
    return code(node)


def _short(node: exp.Expression) -> str:
    """A source by the name the query uses for it: its alias, or its table name."""
    if node.alias:
        return code(node.alias)
    return code(node.name) if isinstance(node, exp.Table) else "nó"


def _match(join: exp.Join) -> str:
    on = join.args.get("on")
    using = join.args.get("using")
    if on is not None:
        return f" khi {condition(on)}"
    if using:
        return f" khi {_join_words([code(u) for u in using])} giống nhau ở hai bên"
    return ""


def join_words(join: exp.Join) -> str:
    table = _table(join.this)
    side = (join.side or "").upper()
    kind = (join.kind or "").upper()
    on = join.args.get("on")
    using = join.args.get("using")
    if kind == "CROSS" or (on is None and not using):
        return f"Ghép mỗi dòng với mọi dòng của {table} (mọi tổ hợp)."
    match = _match(join)
    if side == "LEFT":
        return (
            f"Ghép mỗi dòng với các dòng của {table}{match}; dòng không có dòng khớp vẫn được "
            f"giữ, với NULL ở các cột của {_short(join.this)}."
        )
    if side == "RIGHT":
        return (
            f"Ghép mỗi dòng của {table} với các dòng đến giờ{match}; dòng của "
            f"{_short(join.this)} không có dòng khớp vẫn được giữ, với NULL ở các cột còn lại."
        )
    if side == "FULL":
        return (
            f"Ghép các dòng với các dòng của {table}{match}; dòng không có dòng khớp ở bên nào "
            "cũng được giữ, với NULL ở các cột của bên kia."
        )
    return f"Ghép mỗi dòng với các dòng của {table}{match}; dòng không có dòng khớp bị bỏ."


# ---------- Whole queries ----------


def _sources(select: exp.Select) -> str:
    from_ = select.args.get("from_")
    first = _table(from_.this) if from_ is not None else "không gì"
    joins = select.args.get("joins") or []
    if not joins:
        return first
    return f"{first} ghép với {_join_words([_table(j.this) for j in joins])}"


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
    text = f"{columns} của {_sources(node)}"
    where = node.args.get("where")
    if where is not None:
        text += f" khi {condition(where.this)}"
    group = node.args.get("group")
    if group is not None and group.expressions:
        text += f", theo từng {_join_words([code(e) for e in group.expressions])}"
    return text


def _rows_of(node: exp.Expression) -> str:
    """The rows an EXISTS looks for (its SELECT list does not matter): `t` where …"""
    if isinstance(node, exp.Subquery):
        node = node.this
    if not isinstance(node, exp.Select):
        return code(node)
    where = node.args.get("where")
    return _sources(node) + (f" khi {condition(where.this)}" if where is not None else "")


def select_summary(select: exp.Select) -> str:
    """What one SELECT returns, in a few short sentences."""
    group = select.args.get("group")
    keys = list(group.expressions) if group is not None else []
    columns = _join_words([column_words(e) for e in select.expressions])
    sentences = []
    if group is not None and (keys or group.args.get("all")):
        per = _join_words([code(k) for k in keys]) if keys else "tổ hợp các cột thường"
        sentences.append(f"Một dòng cho mỗi {per}, hiện {columns}.")
    elif _aggregates_of(select):
        sentences.append(f"Một dòng duy nhất, hiện {columns}.")
    else:
        sentences.append(f"Một dòng cho mỗi dòng của {_sources(select)}, hiện {columns}.")
    rows = (
        f"Các dòng lấy từ {_sources(select)}" if group is not None or _aggregates_of(select) else ""
    )
    where = select.args.get("where")
    if where is not None:
        rows = (
            f"{rows}, chỉ những dòng mà {condition(where.this)}"
            if rows
            else f"Chỉ những dòng mà {condition(where.this)}"
        )
    if rows:
        sentences.append(rows + ".")
    having = select.args.get("having")
    if having is not None:
        sentences.append(f"Chỉ giữ những nhóm mà {condition(having.this)}.")
    qualify = select.args.get("qualify")
    if qualify is not None:
        sentences.append(f"Chỉ giữ những dòng mà {condition(qualify.this)}.")
    distinct = select.args.get("distinct")
    if distinct is not None:
        on = distinct.args.get("on")
        sentences.append(
            f"Chỉ dòng đầu tiên cho mỗi {_join_words([code(e) for e in on.expressions])}."
            if on is not None
            else "Dòng trùng chỉ hiện một lần."
        )
    order = select.args.get("order")
    if order is not None:
        sentences.append(f"Sắp xếp theo {_ordering(order.expressions)}.")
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
    return "dòng đầu" if n == "1" else f"{n} dòng đầu"


def _limit_words(select: exp.Expression) -> str | None:
    limit = _number(select.args.get("limit"))
    offset = _number(select.args.get("offset"))
    if limit and offset:
        return f"Bỏ qua {_rows(offset)}, rồi giữ {limit} dòng."
    if limit:
        return f"Giữ {_rows(limit)}."
    if offset:
        return f"Bỏ qua {_rows(offset)}."
    return None


_SET_WORDS = {
    (exp.Union, True): "gộp lại, dòng trùng chỉ hiện một lần",
    (exp.Union, False): "gộp lại, giữ cả dòng trùng",
    (exp.Intersect, True): "chỉ những dòng có ở cả hai",
    (exp.Intersect, False): "chỉ những dòng có ở cả hai, với số lần có ở cả hai",
    (exp.Except, True): "những dòng của phần đầu không có ở phần sau",
    (exp.Except, False): "những dòng của phần đầu, bớt đi số bản có ở phần sau",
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
            f"Hai phần, {how}. Phần đầu: {query_summary(node.this)} "
            f"Phần sau: {query_summary(node.expression)}"
        )
        order = node.args.get("order")
        if order is not None:
            text += f" Sắp xếp theo {_ordering(order.expressions)}."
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
            f"Bắt đầu với: {query_summary(body.this)} Sau đó, mỗi vòng thêm: "
            f"{query_summary(body.expression)} Dừng khi một vòng không thêm được gì"
            + (" (dòng trùng bị bỏ)." if body.args.get("distinct") else ".")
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
    return f"Một danh sách cố định {n} dòng{columns}."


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
    (exp.Union, True): "Gộp các dòng của hai phần; dòng trùng chỉ hiện một lần.",
    (exp.Union, False): "Gộp các dòng của hai phần, giữ cả dòng trùng.",
    (exp.Intersect, True): "Giữ những dòng có ở cả hai phần, mỗi dòng một lần.",
    (exp.Intersect, False): "Giữ những dòng có ở cả hai phần, với số lần có ở cả hai.",
    (exp.Except, True): "Giữ những dòng của phần đầu mà phần sau không có.",
    (exp.Except, False): "Giữ những dòng của phần đầu, bớt một bản cho mỗi bản có ở phần sau.",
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
                "Chạy lại phần đệ quy trên các dòng mà vòng trước vừa thêm, "
                "cho tới khi một vòng không thêm được gì."
            )
        distinct = bool(select.args.get("distinct"))
        return next(
            (w for (k, d), w in _SET_STEP.items() if isinstance(select, k) and d == distinct),
            None,
        )
    if kind == "per_row":
        label = (step.detail or {}).get("subquery") or "truy vấn con"
        if isinstance(select, exp.Exists):
            rows = _rows_of(select.this)
            return f"Chạy {label} một lần cho mỗi dòng: có dòng nào trong {rows} không?"
        return f"Chạy {label} một lần cho mỗi dòng: {subquery_words(select)}."
    if isinstance(select, exp.SetOperation) and kind in ("order", "limit"):
        if kind == "order" and select.args.get("order"):
            return f"Sắp xếp các dòng đã gộp theo {_ordering(select.args['order'].expressions)}."
        return _limit_words(select) if kind == "limit" else None
    if not isinstance(select, exp.Select):
        return None
    args = select.args
    if kind == "group" and not args.get("group"):
        aggs = _join_words(_unique(_aggregate(a) or code(a) for a in _aggregates_of(select)))
        return f"Tính {aggs} trên mọi dòng (một nhóm)." if aggs else None
    if kind == "from":
        from_ = args.get("from_")
        if from_ is None:
            return None
        source = (step.detail or {}).get("cte_source")
        table = isinstance(from_.this, exp.Table)
        made = " (do câu WITH của nó tạo ra)" if source and table else ""
        if isinstance(from_.this, exp.Values):
            return f"Bắt đầu từ {_table(from_.this)}."
        return f"Bắt đầu từ các dòng của {_table(from_.this)}{made}."
    if kind == "join":
        all_joins = args.get("joins") or []
        return join_words(all_joins[joins]) if joins < len(all_joins) else None
    if kind == "where" and args.get("where"):
        return f"Giữ những dòng mà {condition(args['where'].this)}."
    if kind == "group" and args.get("group"):
        group = args["group"]
        keys = _join_words([code(k) for k in group.expressions])
        per = keys or "tổ hợp các cột thường"
        aggs = _unique(_aggregate(a) or code(a) for a in _aggregates_of(select))
        tail = f"; với mỗi nhóm, tính {_join_words(aggs)}" if aggs else ""
        return f"Tạo một nhóm cho mỗi {per}{tail}."
    if kind == "having" and args.get("having"):
        return f"Giữ những nhóm mà {condition(args['having'].this)}."
    if kind == "window":
        groups = group_windows(find_windows(select))
        if windows < len(groups):
            fns = [_window(fn.node) for fn in groups[windows].functions]
            return f"Tính {_join_words(fns)}."
        return None
    if kind == "qualify" and args.get("qualify"):
        return f"Giữ những dòng mà {condition(args['qualify'].this)}."
    if kind == "select":
        return f"Hiện {_join_words([column_words(e) for e in select.expressions])}."
    if kind == "distinct" and args.get("distinct"):
        on = args["distinct"].args.get("on")
        if on is not None:
            keys = _join_words([code(e) for e in on.expressions])
            return f"Chỉ giữ dòng đầu tiên cho mỗi {keys}."
        return "Bỏ dòng trùng: mỗi dòng khác nhau được giữ một lần."
    if kind == "order" and args.get("order"):
        return f"Sắp xếp theo {_ordering(args['order'].expressions)}."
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
