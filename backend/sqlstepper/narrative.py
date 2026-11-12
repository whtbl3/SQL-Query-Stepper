"""What the query is for, said as a person would (spec 030).

Built on the wording of `meaning.py`, by fixed rules over the user's parsed query: a
purpose sentence for the shapes recognised here (a list with conditions, a top-N, a total
over all rows, per-group counts and totals, two simple queries combined); None otherwise,
and the panel shows the plain summary instead. In Vietnamese (spec 049) and English
(spec 057), every phrase written once in both with `t(vi, en)`; a table is named as it is
written, in backticks ("`big_orders`").
"""

from dataclasses import dataclass
from typing import Any

import sqlglot
from sqlglot import exp

from sqlstepper.i18n import t
from sqlstepper.meaning import (
    _aggregate,
    _aggregates_of,
    _join_words,
    _limit_words,
    _value,
    code,
    column_words,
    condition,
    expression_words,
    share,
    strip_default,
)

Schema = dict[str, dict[str, str]]


def _count_verb() -> str:
    return t("đếm", "count")


def _compute_verb() -> str:
    return t("tính", "compute")


def _named_as(name: str) -> str:
    """(đặt tên `n`) / (as `n`): a column's name after its words."""
    return t(f" (đặt tên {name})", f" (as {name})")


PEOPLE = {
    "customers", "employees", "users", "people", "persons", "students", "members",
    "clients", "staff", "authors", "managers", "teachers", "players",
}  # fmt: skip
# Columns that name one thing of their table: grouping by them is grouping by that thing,
# and alone they need the table's name to read well ("customer name").
IDENTIFYING = {"id", "name", "title", "email", "code", "username"}
GENERIC = IDENTIFYING | {"type", "date", "status", "value", "kind"}


# ---------- Nouns ----------


def noun(name: str) -> str:
    """big_orders → big orders."""
    return name.replace("_", " ").strip().lower()


def singular(words: str) -> str:
    if words.endswith("ies"):
        return words[:-3] + "y"
    if words.endswith(("ses", "xes", "ches", "shes")):
        return words[:-2]
    if words.endswith("s") and not words.endswith("ss"):
        return words[:-1]
    return words


def plural(words: str) -> str:
    if words.endswith(("ss", "us", "x", "ch", "sh")):
        return words + "es"
    if words.endswith("s"):
        return words
    if words.endswith("y") and not words.endswith(("ay", "ey", "oy", "uy")):
        return words[:-1] + "ies"
    return words + "s"


@dataclass
class Source:
    name: str  # as the query refers to it (alias or name)
    table: str  # the table or CTE name (a subquery: its alias)
    node: exp.Expression


class Context:
    """What the rules need across one query: CTE names and what they hold, and which
    table an unqualified column comes from."""

    def __init__(self, tree: exp.Expression, schema: Schema | None) -> None:
        self.ctes: dict[str, exp.CTE] = {}
        with_ = tree.args.get("with_")
        if with_ is not None:
            self.ctes = {c.alias.lower(): c for c in with_.expressions}
        self.columns = _column_owners(tree, schema)

    def is_cte(self, table: str) -> bool:
        return table.lower() in self.ctes

    def things(self, table: str) -> str:
        """`customers`: a table or CTE by its name, as written."""
        return code(table)

    def thing(self, table: str) -> str:
        return self.things(table)

    def described(self, table: str) -> str:
        """`big_orders` (`orders` có `amount` lớn hơn hoặc bằng 75): a CTE and what it holds."""
        words = self.things(table)
        cte = self.ctes.get(table.lower())
        shape = _simple_filter(cte.this) if cte is not None else None
        if shape and shape[1] is not None:
            return f"{words} ({code(shape[0])} {_whose(shape[1])})"
        return words


def _column_owners(tree: exp.Expression, schema: Schema | None) -> dict[str, str]:
    """Column name → the one table of the query that has it."""
    if not schema:
        return {}
    tables = {t.name.lower() for t in tree.find_all(exp.Table)}
    seen: dict[str, set[str]] = {}
    for table, columns in schema.items():
        if table.lower() in tables:
            for c in columns:
                seen.setdefault(c.lower(), set()).add(table)
    return {c: next(iter(ts)) for c, ts in seen.items() if len(ts) == 1}


def sources(select: exp.Select) -> list[Source]:
    from_ = select.args.get("from_")
    nodes = ([from_.this] if from_ is not None else []) + [
        j.this for j in select.args.get("joins") or []
    ]
    return [
        Source(n.alias_or_name, n.name if isinstance(n, exp.Table) else (n.alias or "subquery"), n)
        for n in nodes
    ]


def owner(column: exp.Expression, select: exp.Select, ctx: Context) -> str | None:
    """The table (or CTE) a column comes from, when it can be told."""
    if not isinstance(column, exp.Column):
        return None
    srcs = sources(select)
    if column.table:
        found = [s for s in srcs if s.name == column.table]
        return found[0].table if len(found) == 1 else None
    if len(srcs) == 1:
        return srcs[0].table
    return ctx.columns.get(column.name.lower())


def column_noun(column: exp.Expression, select: exp.Expression, ctx: Context) -> str:
    """c.name → `name` của `customers`, c.city → `city`; else its words."""
    if not isinstance(column, exp.Column) or not isinstance(select, exp.Select):
        return _value(column)
    words = code(column.name)
    table = owner(column, select, ctx)
    if table and not ctx.is_cte(table) and column.name.lower() in GENERIC:
        words = t(f"{words} của {ctx.thing(table)}", f"{words} of {ctx.thing(table)}")
    return words


def _order_words(select: exp.Expression, ctx: Context) -> str | None:
    order = select.args.get("order")
    if order is None:
        return None
    items = []
    for o in order.expressions:
        target = o.this if isinstance(o, exp.Ordered) else o
        words = column_noun(target, select, ctx)
        if isinstance(o, exp.Ordered) and o.args.get("desc"):
            words += t(" (lớn nhất trước)", " (largest first)")
        items.append(words)
    return t(", rồi theo ", ", then by ").join(items)


def _unique_nodes(nodes: list[exp.Expression]) -> list[exp.Expression]:
    out: list[exp.Expression] = []
    for n in nodes:
        if all(n != o for o in out):
            out.append(n)
    return out


def _alias_of(node: exp.Expression, select: exp.Select) -> str | None:
    for e in select.expressions:
        if isinstance(e, exp.Alias) and e.this == node:
            return e.alias
    return None


def _named(node: exp.Expression, select: exp.Select) -> str:
    name = _alias_of(node, select)
    return _named_as(code(name)) if name else ""


# ---------- Shapes ----------


def _simple_filter(select: exp.Expression) -> tuple[str, exp.Expression | None] | None:
    """A query that only filters one table (no join, group, aggregate, window): its table
    and its condition."""
    if not isinstance(select, exp.Select):
        return None
    if (
        select.args.get("joins")
        or select.args.get("group")
        or _aggregates_of(select)
        or select.find(exp.Window)
    ):
        return None
    srcs = sources(select)
    if len(srcs) != 1 or not isinstance(srcs[0].node, exp.Table):
        return None
    where = select.args.get("where")
    return srcs[0].table, where.this if where is not None else None


def _exists(cond: exp.Expression) -> str | None:
    """[NOT] EXISTS (one table, linked to the outer row by equal columns) → '(không) có
    `orders` [có …]'."""
    negated = isinstance(cond, exp.Not)
    node = cond.this.unnest() if negated else cond
    if not isinstance(node, exp.Exists):
        return None
    sub = node.this.this if isinstance(node.this, exp.Subquery) else node.this
    if not isinstance(sub, exp.Select) or sub.args.get("joins") or sub.args.get("group"):
        return None
    srcs = sources(sub)
    if len(srcs) != 1 or not isinstance(srcs[0].node, exp.Table):
        return None
    inner = srcs[0].name
    where = sub.args.get("where")
    tests = (
        list(where.this.flatten())
        if where is not None and isinstance(where.this, exp.And)
        else ([where.this] if where is not None else [])
    )

    def link(t: exp.Expression) -> bool:
        return (
            isinstance(t, exp.EQ)
            and isinstance(t.left, exp.Column)
            and isinstance(t.right, exp.Column)
            and (t.left.table == inner) != (t.right.table == inner)
        )

    rest = [t for t in tests if not link(t)]
    if len(rest) == len(tests):
        return None  # not linked to the outer row: not "have"
    table = code(srcs[0].table)
    words = (
        t(f"không có {table}", f"without {table}") if negated else t(f"có {table}", f"with {table}")
    )
    if rest:
        words += " " + _whose(exp.and_(*rest) if len(rest) > 1 else rest[0])
    return words


def _whose(cond: exp.Expression) -> str:
    """'có `amount` lớn hơn hoặc bằng 75': the rows a condition keeps."""
    have = _exists(cond)
    if have:
        return have
    words = condition(cond)
    if isinstance(cond, (exp.Is, exp.In, exp.Like, exp.ILike, exp.Between)):
        lead = cond.this
    elif isinstance(cond, (exp.And, exp.Or)):
        lead = None
    elif isinstance(cond, exp.Binary):
        lead = cond.left
    else:
        lead = None
    if isinstance(lead, exp.Column):
        return t(f"có {words}", f"where {words}")
    return t(f"mà {words}", f"where {words}")


def _count_bound(cond: exp.Expression) -> str | None:
    """COUNT(*) >= 2 → 'ít nhất 2'."""
    words = {
        exp.GTE: t("ít nhất", "at least"),
        exp.GT: t("nhiều hơn", "more than"),
        exp.EQ: t("đúng", "exactly"),
        exp.LTE: t("nhiều nhất", "at most"),
        exp.LT: t("ít hơn", "fewer than"),
    }
    for kind, word in words.items():
        if (
            isinstance(cond, kind)
            and _is_count_star(cond.left)
            and isinstance(cond.right, exp.Literal)
        ):
            return f"{word} {cond.right.sql(dialect='duckdb')}"
    return None


def _is_count_star(node: exp.Expression) -> bool:
    return isinstance(node, exp.Count) and (node.this is None or isinstance(node.this, exp.Star))


@dataclass
class Grouping:
    """What a group stands for: one thing of a table (a customer), or a key (a city)."""

    keys: list[exp.Expression]
    key_table: str
    per_thing: bool
    counted: Source  # the rows that make up a group (what COUNT(*) counts)
    joined: bool

    def each(self, ctx: Context, select: exp.Select) -> str:
        if self.per_thing:
            return ctx.thing(self.key_table)
        return _join_words([column_noun(k, select, ctx) for k in self.keys])

    def all(self, ctx: Context, select: exp.Select) -> str:
        if self.per_thing:
            return ctx.things(self.key_table)
        return self.each(ctx, select)


def grouping(select: exp.Select, ctx: Context) -> Grouping | None:
    group = select.args.get("group")
    if group is None or not group.expressions:
        return None
    keys = list(group.expressions)
    tables = {owner(k, select, ctx) for k in keys}
    if None in tables or len(tables) != 1:
        return None
    key_table = tables.pop()
    assert key_table is not None
    srcs = sources(select)
    others = [s for s in srcs if s.table != key_table]
    if len(others) > 1:
        return None
    counted = others[0] if others else srcs[0]
    per_thing = all(
        isinstance(k, exp.Column)
        and (k.name.lower() in IDENTIFYING or k.name.lower().endswith(("_id", "_name")))
        for k in keys
    )
    return Grouping(keys, key_table, per_thing, counted, bool(others))


def _work(aggs: list[exp.Expression], g: Grouping, select: exp.Select, ctx: Context) -> list[str]:
    """đếm `big_orders` (đặt tên `big`), tính tổng `o.amount` (đặt tên …)."""
    out = []
    for a in _unique_nodes(aggs):
        if _is_count_star(a):
            out.append(f"{_count_verb()} {ctx.things(g.counted.table)}{_named(a, select)}")
        else:
            words = _aggregate(a) or code(a)
            out.append(f"{_compute_verb()} {words}{_named(a, select)}")
    return out


def _bare(e: exp.Expression) -> exp.Expression:
    return e.this if isinstance(e, exp.Alias) else e


def _unqualified(node: exp.Expression) -> exp.Expression:
    """l.monetary → monetary: inside a purpose the table is already said."""
    return node.copy().transform(
        lambda n: exp.column(n.name) if isinstance(n, exp.Column) and n.table else n
    )


def _counted_noun(column: exp.Expression) -> str | None:
    """customer_id → `customer_id`: what counting an id column counts."""
    if isinstance(column, exp.Column) and column.name.lower().endswith("_id"):
        return code(column.name)
    return None


def _output_phrases(
    select: exp.Select, g: Grouping, ctx: Context, each: str
) -> list[tuple[str, str]]:
    """Per output column of a grouped query: ("đếm", "`customers` (đặt tên …)") or
    ("tính", "tổng `monetary` (đặt tên …)")."""
    out = []
    for e in select.expressions:
        node = _bare(e)
        if any(node == k for k in g.keys):
            continue
        named = _named_as(code(e.alias)) if isinstance(e, exp.Alias) else ""
        plain = strip_default(node)
        found = share(node)
        if _is_count_star(plain):
            out.append((_count_verb(), f"{ctx.things(g.counted.table)}{named}"))
        elif isinstance(plain, exp.Count) and isinstance(plain.this, exp.Distinct):
            things = _counted_noun(plain.this.expressions[0]) if plain.this.expressions else None
            words = (
                t(f"số {things} khác nhau", f"the number of distinct {things}")
                if things
                else (_aggregate(plain) or code(plain))
            )
            out.append((_compute_verb(), f"{words}{named}"))
        elif isinstance(plain, exp.Count) and _counted_noun(plain.this):
            out.append((_count_verb(), f"{_counted_noun(plain.this)}{named}"))
        elif found:
            part, percent = found
            name = next(
                (
                    code(o.alias)
                    for o in select.expressions
                    if isinstance(o, exp.Alias) and strip_default(o.this) == strip_default(part)
                ),
                None,
            ) or expression_words(_unqualified(strip_default(part)))
            pct = t(", theo phần trăm", ", in percent") if percent else ""
            out.append(
                (
                    _compute_verb(),
                    t(
                        f"tỉ lệ {name} của mỗi {each} trên tổng chung{pct}{named}",
                        f"each {each}'s share of the overall {name}{pct}{named}",
                    ),
                )
            )
        elif isinstance(plain, exp.AggFunc) and _aggregate(plain):
            words = _aggregate(_unqualified(plain)) or ""
            out.append((_compute_verb(), f"{words}{named}"))
        else:
            out.append((_compute_verb(), f"{expression_words(node)}{named}"))
    return out


def _verbs(phrases: list[tuple[str, str]]) -> str:
    """đếm A, tính B và C: phrases with the same verb after each other share it."""
    runs: list[tuple[str, list[str]]] = []
    for verb, words in phrases:
        if runs and runs[-1][0] == verb:
            runs[-1][1].append(words)
        else:
            runs.append((verb, [words]))
    return _join_words([f"{verb} {_join_words(words)}" for verb, words in runs])


def _order_with_helpers(
    select: exp.Select, helpers: list[exp.Expression], each: str, ctx: Context
) -> str:
    """ORDER BY a grouped column kept only to sort by: '`sort_key` của `segment`'."""
    items = []
    for o in select.args["order"].expressions:
        target = o.this if isinstance(o, exp.Ordered) else o
        if any(target == h for h in helpers) and isinstance(target, exp.Column):
            words = t(f"{code(target.name)} của {each}", f"{code(target.name)} of {each}")
        else:
            words = column_noun(target, select, ctx)
        if isinstance(o, exp.Ordered) and o.args.get("desc"):
            words += t(" (lớn nhất trước)", " (largest first)")
        items.append(words)
    return t(", rồi theo ", ", then by ").join(items)


def _agg_words(a: exp.Expression, rows: Source, ctx: Context) -> str:
    if _is_count_star(a):
        return t("số dòng", "the number of rows")
    return _aggregate(a) or code(a)


# ---------- Purpose ----------


def purpose(tree: exp.Expression, ctx: Context) -> str | None:
    if isinstance(tree, exp.SetOperation):
        return _set_purpose(tree, ctx)
    if not isinstance(tree, exp.Select):
        return None
    with_ = tree.args.get("with_")
    if with_ is not None and with_.args.get("recursive"):
        return None
    srcs = sources(tree)
    if not srcs:
        return None
    where = tree.args.get("where")
    order = _order_words(tree, ctx)
    limit = _limit_words(tree)
    tail = [t(f"sắp xếp theo {order}", f"sort by {order}")] if order else []
    aggs = _aggregates_of(tree)

    if tree.args.get("group") is not None:
        g = grouping(tree, ctx)
        if g is None:
            return None
        having = tree.args.get("having")
        work = _work(aggs, g, tree, ctx)
        if g.per_thing:
            things = ctx.things(g.key_table)
            text = t(f"Tìm các dòng của {things}", f"Find the rows of {things}")
            if having is not None:
                bound = _count_bound(having.this)
                counted = ctx.described(g.counted.table)
                test = condition(having.this)
                text += (
                    t(f" có {bound} dòng của {counted}", f" with {bound} rows of {counted}")
                    if bound
                    else t(f" mà {test}", f" where {test}")
                )
            elif g.joined:
                counted = ctx.described(g.counted.table)
                text += t(f" kèm {counted}", f" with {counted}")
            parts = [text]
            if work:
                done, each_row = _join_words(work), g.each(ctx, tree)
                parts.append(
                    t(f"{done} cho mỗi dòng của {each_row}", f"{done} for each row of {each_row}")
                )
            if where is not None:
                whose = _whose(where.this)
                parts.append(t(f"chỉ tính những dòng {whose}", f"only counting the rows {whose}"))
        else:
            shown = [k for k in g.keys if any(_bare(e) == k for e in tree.expressions)]
            helpers = [k for k in g.keys if k not in shown]
            if not shown:
                shown, helpers = g.keys, []
            each = _join_words([column_noun(k, tree, ctx) for k in shown])
            phrases = _output_phrases(tree, g, ctx, each)
            text = t(f"Với mỗi {each}", f"For each {each}")
            joins = tree.args.get("joins") or []
            left = joins and (joins[0].side or "").upper() == "LEFT"
            if g.joined and left and srcs[0].table == g.key_table:
                # LEFT JOIN from the keys' table: groups with nothing to count stay.
                cut = _named_as("").removesuffix(")").rstrip()  # " (đặt tên" / " (as"
                counted = next(
                    (w.split(cut)[0] for v, w in phrases if v == _count_verb()),
                    ctx.things(g.counted.table),
                )
                text += t(
                    f" (kể cả {each} không có {counted})", f" (including {each} with no {counted})"
                )
            text += f", {_verbs(phrases)}" if phrases else ""
            if where is not None:
                whose = _whose(where.this)
                text += t(f", chỉ tính những dòng {whose}", f", only counting the rows {whose}")
            parts = [text]
            if having is not None:
                bound = _count_bound(having.this)
                counted = ctx.things(g.counted.table)
                test = condition(having.this)
                parts.append(
                    t(
                        f"chỉ giữ những {each} có {bound} dòng của {counted}",
                        f"only keep the {each} with {bound} rows of {counted}",
                    )
                    if bound
                    else t(f"chỉ giữ những {each} mà {test}", f"only keep the {each} where {test}")
                )
            if helpers and tree.args.get("order") is not None:
                keys = _order_with_helpers(tree, helpers, each, ctx)
                tail = [t(f"sắp xếp theo {keys}", f"sort by {keys}")]
        return _sentence(parts + tail, limit)

    if aggs:
        if len(srcs) > 1:
            return None
        words = [f"{_agg_words(a, srcs[0], ctx)}{_named(a, tree)}" for a in _unique_nodes(aggs)]
        rows = ctx.described(srcs[0].table)
        text = t(
            f"Tính {_join_words(words)} trên mọi dòng của {rows}",
            f"Compute {_join_words(words)} over every row of {rows}",
        )
        if where is not None:
            text += f" {_whose(where.this)}"
        return text + "."

    # A list of rows.
    columns = _join_words([_shown(e) for e in tree.expressions])
    lim = tree.args.get("limit")
    top = (
        lim.expression.sql(dialect="duckdb")
        if tree.args.get("order") is not None
        and lim is not None
        and lim.expression is not None
        and not tree.args.get("offset")
        else None
    )
    rows = ctx.described(srcs[0].table)
    if tree.args.get("distinct") is not None:
        text = t(
            f"Liệt kê các giá trị khác nhau của {columns} trong {rows}",
            f"List the distinct {columns} in {rows}",
        )
    elif top:
        text = t(
            f"Liệt kê {top} dòng đầu của {rows} theo {order}",
            f"List the first {top} rows of {rows} by {order}",
        )
    else:
        text = t(f"Liệt kê các dòng của {rows}", f"List the rows of {rows}")
    for join, src in zip(tree.args.get("joins") or [], srcs[1:], strict=False):
        other = ctx.described(src.table)
        text += t(f" kèm {other}", f" with {other}")
        if (join.side or "").upper() == "LEFT":
            text += t(" (kể cả những dòng không có)", " (including rows without one)")
    if where is not None:
        text += f" {_whose(where.this)}"
    parts = [text]
    if tree.args.get("distinct") is None:
        parts.append(t(f"hiện {columns}", f"show {columns}"))
    if top:
        return _sentence(parts, None)
    return _sentence(parts + tail, limit)


def _shown(e: exp.Expression) -> str:
    """An output column in a list: a named computed column by its name."""
    if isinstance(e, exp.Alias) and (e.this.find(exp.Window) or not isinstance(e.this, exp.Column)):
        return code(e.alias)
    return column_words(e)


def _simple_list(node: exp.Expression, ctx: Context) -> str | None:
    """`name` của `customers` (có …): a side of a set operation."""
    shape = _simple_filter(node.this if isinstance(node, exp.Subquery) else node)
    if not shape:
        return None
    select = node.this if isinstance(node, exp.Subquery) else node
    columns = _join_words([column_words(e) for e in select.expressions])
    table, cond = shape
    text = t(f"{columns} của {ctx.described(table)}", f"{columns} of {ctx.described(table)}")
    return text + (f" {_whose(cond)}" if cond is not None else "")


def _set_purpose(tree: exp.SetOperation, ctx: Context) -> str | None:
    left, right = _simple_list(tree.this, ctx), _simple_list(tree.expression, ctx)
    if left is None or right is None:
        return None
    distinct = bool(tree.args.get("distinct"))
    if isinstance(tree, exp.Union):
        how = (
            t("mỗi dòng một lần", "each row once")
            if distinct
            else t("giữ cả dòng trùng", "keeping duplicates")
        )
        text = t(
            f"Liệt kê {left} cùng với {right}, {how}", f"List {left} together with {right}, {how}"
        )
    elif isinstance(tree, exp.Intersect):
        text = t(
            f"Liệt kê {left} mà cũng có trong {right}", f"List {left} that are also in {right}"
        )
    else:
        text = t(
            f"Liệt kê {left} mà không có trong {right}", f"List {left} that are not in {right}"
        )
    order = _order_words(tree, ctx)
    parts = [text] + ([t(f"sắp xếp theo {order}", f"sort by {order}")] if order else [])
    return _sentence(parts, _limit_words(tree))


def _sentence(parts: list[str], limit: str | None) -> str:
    """Parts joined with commas, "và" before a last verb (not before "hiện …")."""
    text = parts[0] + "".join(f", {p}" for p in parts[1:-1])
    if len(parts) > 1:
        last = parts[-1]
        plain = (t("hiện", "show"), t("chỉ tính", "only counting"))
        text += f", {last}" if last.startswith(plain) else t(f", và {last}", f", and {last}")
    text += "."
    if limit:
        text += f" {limit}"
    return text


def narrate(sql: str, schema: Schema | None = None, strict: bool = False) -> dict[str, Any] | None:
    """{purpose}: what the query is for; None for shapes the rules do not know."""
    try:
        tree = sqlglot.parse_one(sql, read="duckdb")
        return {"purpose": purpose(tree, Context(tree, schema))}
    except Exception:  # noqa: BLE001 - a wording bug must never break the steps
        if strict:
            raise
        return None
