"""The meaning as a purpose and a short story of steps (spec 030).

Built on the wording of `meaning.py`, by fixed rules over the user's parsed query:
- a purpose sentence for the shapes recognised here (a list with conditions, a top-N, a
  total over all rows, per-group counts and totals, two simple queries combined); None
  otherwise, and the panel shows the plain summary instead;
- the steps told in order: one sentence per CTE (and per side of a set operation), FROM
  with its joins, GROUP BY with what it works out, then the other clauses; each sentence
  lists the steps it tells, so the panel can light them and go to them.
Names read as plain nouns ("big orders"), the written name in backticks the first time.
"""

from dataclasses import dataclass, field
from typing import Any

import sqlglot
from sqlglot import exp

from sqlstepper.meaning import (
    _aggregate,
    _aggregates_of,
    _join_words,
    _limit_words,
    _value,
    _window,
    code,
    column_words,
    condition,
    query_summary,
)
from sqlstepper.paths import Path, path_of

Schema = dict[str, dict[str, str]]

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
    """What the rules need across one query: CTE names and what they hold, which table
    an unqualified column comes from, and the names already given in full."""

    def __init__(self, tree: exp.Expression, schema: Schema | None) -> None:
        self.ctes: dict[str, exp.CTE] = {}
        with_ = tree.args.get("with_")
        if with_ is not None:
            self.ctes = {c.alias.lower(): c for c in with_.expressions}
        self.columns = _column_owners(tree, schema)
        self.seen: set[str] = set()

    def is_cte(self, table: str) -> bool:
        return table.lower() in self.ctes

    def things(self, table: str) -> str:
        """customers → customers, order → orders; a CTE's name as it is."""
        return noun(table) if self.is_cte(table) else plural(noun(table))

    def thing(self, table: str) -> str:
        return singular(self.things(table))

    def first(self, written: str, words: str) -> str:
        """Plain words, with the written name in backticks the first time."""
        if written in self.seen:
            return words
        self.seen.add(written)
        return code(written) if words == written else f"{words} ({code(written)})"

    def described(self, table: str) -> str:
        """big orders (orders whose `amount` is at least 75): a CTE with what it holds."""
        words = self.things(table)
        cte = self.ctes.get(table.lower())
        shape = _simple_filter(cte.this) if cte is not None else None
        if shape and shape[1] is not None:
            return f"{words} ({plural(noun(shape[0]))} {_whose(shape[1])})"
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
    """c.name → customer name, c.city → city, o.order_id → order id; else its words."""
    if not isinstance(column, exp.Column) or not isinstance(select, exp.Select):
        return _value(column)
    words = noun(column.name)
    table = owner(column, select, ctx)
    if table and not ctx.is_cte(table) and column.name.lower() in GENERIC:
        words = f"{ctx.thing(table)} {words}"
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
            words += ", highest first"
        items.append(words)
    return ", then by ".join(items)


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
    return f" (named {code(name)})" if name else ""


def _lower(text: str) -> str:
    return text[:1].lower() + text[1:]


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
    """[NOT] EXISTS (one table, linked to the outer row by equal columns) → 'that have
    (no) orders [whose …]'."""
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
    words = f"that have {'no' if negated else 'some'} {plural(noun(srcs[0].table))}"
    if rest:
        words += " " + _whose(exp.and_(*rest) if len(rest) > 1 else rest[0])
    return words


def _whose(cond: exp.Expression) -> str:
    """'whose `amount` is at least 75' for one test on a column, else 'where …'."""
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
    return f"whose {words}" if isinstance(lead, exp.Column) else f"where {words}"


def _count_bound(cond: exp.Expression) -> str | None:
    """COUNT(*) >= 2 → 'at least 2'."""
    words = {
        exp.GTE: "at least",
        exp.GT: "more than",
        exp.EQ: "exactly",
        exp.LTE: "at most",
        exp.LT: "fewer than",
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
        return plural(self.each(ctx, select))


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
    """count their big orders (named `big`), work out the total `o.amount` (named …)."""
    out = []
    for a in _unique_nodes(aggs):
        if _is_count_star(a):
            whose = "their" if g.per_thing and g.joined else "the"
            out.append(f"count {whose} {ctx.things(g.counted.table)}{_named(a, select)}")
        else:
            words = _aggregate(a) or code(a)
            out.append(f"work out {words}{_named(a, select)}")
    return out


def _agg_words(a: exp.Expression, rows: Source, ctx: Context) -> str:
    if _is_count_star(a):
        return f"the number of {ctx.things(rows.table)}"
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
    tail = [f"sort by {order}"] if order else []
    aggs = _aggregates_of(tree)

    if tree.args.get("group") is not None:
        g = grouping(tree, ctx)
        if g is None:
            return None
        having = tree.args.get("having")
        work = _work(aggs, g, tree, ctx)
        if g.per_thing:
            text = f"Find the {ctx.things(g.key_table)}"
            if having is not None:
                bound = _count_bound(having.this)
                text += (
                    f" {'who' if noun(g.key_table) in PEOPLE else 'that'} have {bound} "
                    f"{ctx.described(g.counted.table)}"
                    if bound
                    else f" whose {condition(having.this).removeprefix('the ')}"
                )
            elif g.joined:
                text += f" with their {ctx.described(g.counted.table)}"
            parts = [text]
            if work:
                parts.append(f"{_join_words(work)} for each {g.each(ctx, tree)}")
            if where is not None:
                parts.append(f"counting only rows {_whose(where.this)}")
        else:
            words = [w.removeprefix("count ").removeprefix("work out ") for w in work]
            words = [
                f"the number of {w.removeprefix('the ')}" if w0.startswith("count ") else w
                for w, w0 in zip(words, work, strict=True)
            ]
            text = f"For each {g.each(ctx, tree)}, work out {_join_words(words)}"
            if g.joined:
                text += f" of its {ctx.described(g.counted.table)}"
            if where is not None:
                text += f", counting only rows {_whose(where.this)}"
            parts = [text]
            if having is not None:
                bound = _count_bound(having.this)
                parts.append(
                    f"keep only the {g.all(ctx, tree)} with {bound} {ctx.things(g.counted.table)}"
                    if bound
                    else f"keep only the {g.all(ctx, tree)} where {condition(having.this)}"
                )
        return _sentence(parts + tail, limit)

    if aggs:
        if len(srcs) > 1:
            return None
        words = [f"{_agg_words(a, srcs[0], ctx)}{_named(a, tree)}" for a in _unique_nodes(aggs)]
        text = f"Work out {_join_words(words)} over all {ctx.described(srcs[0].table)}"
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
    if tree.args.get("distinct") is not None:
        text = f"List the different {columns} found in the {ctx.described(srcs[0].table)}"
    elif top:
        text = f"List the top {top} {ctx.described(srcs[0].table)} by {order}"
    else:
        text = f"List the {ctx.described(srcs[0].table)}"
    for join, src in zip(tree.args.get("joins") or [], srcs[1:], strict=False):
        text += f" with their {ctx.described(src.table)}"
        if (join.side or "").upper() == "LEFT":
            text += " (also those with none)"
    if where is not None:
        text += f" {_whose(where.this)}"
    parts = [text]
    if tree.args.get("distinct") is None:
        parts.append(f"showing {columns}")
    if top:
        return _sentence(parts, None)
    return _sentence(parts + tail, limit)


def _shown(e: exp.Expression) -> str:
    """An output column in a list: a named computed column by its name."""
    if isinstance(e, exp.Alias) and (e.this.find(exp.Window) or not isinstance(e.this, exp.Column)):
        return code(e.alias)
    return column_words(e)


_SET_PURPOSE = {
    (exp.Union, True): "each once",
    (exp.Union, False): "repeats kept",
}


def _simple_list(node: exp.Expression, ctx: Context) -> str | None:
    """`name` of the customers (whose …): a side of a set operation."""
    shape = _simple_filter(node.this if isinstance(node, exp.Subquery) else node)
    if not shape:
        return None
    select = node.this if isinstance(node, exp.Subquery) else node
    columns = _join_words([column_words(e) for e in select.expressions])
    table, cond = shape
    text = f"{columns} of the {ctx.described(table)}"
    return text + (f" {_whose(cond)}" if cond is not None else "")


def _set_purpose(tree: exp.SetOperation, ctx: Context) -> str | None:
    left, right = _simple_list(tree.this, ctx), _simple_list(tree.expression, ctx)
    if left is None or right is None:
        return None
    distinct = bool(tree.args.get("distinct"))
    if isinstance(tree, exp.Union):
        how = "each once" if distinct else "repeats kept"
        text = f"List the {left} together with the {right}, {how}"
    elif isinstance(tree, exp.Intersect):
        text = f"List the {left} that are also among the {right}"
    else:
        text = f"List the {left} that are not among the {right}"
    order = _order_words(tree, ctx)
    parts = [text] + ([f"sort by {order}"] if order else [])
    return _sentence(parts, _limit_words(tree))


def _sentence(parts: list[str], limit: str | None) -> str:
    """Parts joined with commas, "and" before a last verb (not before "showing …")."""
    text = parts[0] + "".join(f", {p}" for p in parts[1:-1])
    if len(parts) > 1:
        last = parts[-1]
        text += f", {last}" if last.startswith(("showing", "counting")) else f", and {last}"
    text += "."
    if limit:
        text += f" {limit}"
    return text


# ---------- The story of steps ----------


@dataclass
class Telling:
    text: str
    path: Path
    kinds: set[str] | None  # None: every step of the part at `path` and below
    steps: list[int] = field(default_factory=list)


def _connect(i: int, n: int) -> str:
    if n == 1:
        return ""
    if i == 0:
        return "First, "
    if i == n - 1:
        return "Finally, "
    return "Then, " if i % 2 else "Next, "


def _rows_words(node: exp.Expression, ctx: Context) -> str:
    """A query's rows in a few words, for the parts of a recursive CTE."""
    shape = _simple_filter(node)
    if shape:
        table, cond = shape
        return f"the {ctx.things(table)}" + (f" {_whose(cond)}" if cond is not None else "")
    if isinstance(node, exp.Select) and node.args.get("joins"):
        srcs = sources(node)
        others = [s for s in srcs[1:] if not ctx.is_cte(s.table)]
        first = srcs[0]
        join = node.args["joins"][0]
        on = join.args.get("on")
        linked = f" (where {condition(on)})" if on is not None else ""
        if ctx.is_cte(srcs[1].table) and not others:
            return f"the {ctx.things(first.table)} linked to the rows of the round before{linked}"
    return _lower(query_summary(node)).rstrip(".")


def _cte_telling(cte: exp.CTE, ctx: Context, recursive: bool) -> str:
    name = ctx.first(cte.alias, noun(cte.alias))
    body = cte.this
    if recursive and isinstance(body, exp.Union):
        return (
            f"build the {name} round by round: start with {_rows_words(body.this, ctx)}, "
            f"then keep adding {_rows_words(body.expression, ctx)}, until a round adds "
            "nothing."
        )
    shape = _simple_filter(body)
    if shape:
        table, cond = shape
        source = ctx.first(table, ctx.things(table))
        if cond is not None:
            return f"take the {name} from {source}: those {_whose(cond)}."
        return f"take the {name}: all the {source}."
    return f"work out the {name}: {_lower(query_summary(body))}"


def _start_telling(select: exp.Select, ctx: Context) -> str:
    srcs = sources(select)
    first = srcs[0]
    joins = select.args.get("joins") or []
    if not joins:
        return f"take the {ctx.first(first.table, ctx.things(first.table))}"
    one = ctx.first(first.table, ctx.thing(first.table))
    each = ctx.thing(first.table)
    texts = []
    for j, src in zip(joins, srcs[1:], strict=False):
        them = ctx.first(src.table, ctx.things(src.table))
        on, using = j.args.get("on"), j.args.get("using")
        side = (j.side or "").upper()
        if (j.kind or "").upper() == "CROSS" or (on is None and not using):
            texts.append(f"pair every {one} with every one of the {them}")
            continue
        if using:
            key = f", on {_join_words([code(u) for u in using])}"
        elif (
            isinstance(on, exp.EQ)
            and isinstance(on.left, exp.Column)
            and isinstance(on.right, exp.Column)
            and on.left.name == on.right.name
        ):
            key = f", on {code(on.left.name)}"
        else:
            key = f", where {condition(on)}"
        if side == "RIGHT":
            text = (
                f"match each of the {them} with its {ctx.things(first.table)}{key}, "
                "keeping the ones that have none"
            )
        else:
            text = f"match each {one} with their {them}{key}"
            if side == "LEFT":
                text += f", keeping the {ctx.things(first.table)} that have none"
            elif side == "FULL":
                text += ", keeping rows without a match on either side"
        texts.append(text)
        one = each
    return _join_words(texts)


def tell(tree: exp.Expression, ctx: Context) -> list[Telling]:
    out: list[Telling] = []
    with_ = tree.args.get("with_")
    if with_ is not None:
        recursive = bool(with_.args.get("recursive"))
        for cte in with_.expressions:
            out.append(Telling(_cte_telling(cte, ctx, recursive), path_of(cte.this, tree), None))
    if isinstance(tree, exp.SetOperation):
        for side in (tree.this, tree.expression):
            words = _simple_list(side, ctx) or _lower(query_summary(side)).rstrip(".")
            out.append(Telling(f"take the {words}.", path_of(side, tree), None))
        distinct = bool(tree.args.get("distinct"))
        how = {
            exp.Union: "put the two together" + (", each row once" if distinct else ""),
            exp.Intersect: "keep the rows found in both",
            exp.Except: "keep the rows of the first that the second does not have",
        }
        verb = next((w for k, w in how.items() if isinstance(tree, k)), "combine the two")
        out.append(Telling(f"{verb}.", (), {"setop"}))
        order = _order_words(tree, ctx)
        if order:
            out.append(Telling(f"sort the result by {order}.", (), {"order"}))
        limit = _limit_words(tree)
        if limit:
            out.append(Telling(_lower(limit), (), {"limit"}))
        return out
    if not isinstance(tree, exp.Select):
        return out

    select = tree
    where = select.args.get("where")
    start = _start_telling(select, ctx)
    if where is not None and not select.args.get("joins"):
        out.append(Telling(f"{start} {_whose(where.this)}.", (), {"from", "where", "per_row"}))
        where = None
    else:
        out.append(Telling(f"{start}.", (), {"from", "join"}))
    if where is not None:
        out.append(Telling(f"keep only the rows {_whose(where.this)}.", (), {"where", "per_row"}))

    aggs = _aggregates_of(select)
    g = grouping(select, ctx)
    if select.args.get("group") is not None:
        keys = list(select.args["group"].expressions)
        per = _join_words(
            [ctx.first(k.sql(dialect="duckdb"), column_noun(k, select, ctx)) for k in keys]
        )
        text = f"group by {per}" if keys else "group the rows"
        if g is not None and aggs:
            work = _work(aggs, g, select, ctx)
            each = g.each(ctx, select)
            if g.per_thing and g.joined:
                work = [w.replace("count their ", f"count each {each}'s ", 1) for w in work]
                text += f" and {_join_words(work)}"
            else:
                text += f", then {_join_words(work)} for each {each}"
        elif aggs:
            words = [f"{_aggregate(a) or code(a)}{_named(a, select)}" for a in _unique_nodes(aggs)]
            text += f" and work out {_join_words(words)} for each group"
        out.append(Telling(text + ".", (), {"group", "select"}))
    elif aggs:
        first = sources(select)[0] if sources(select) else None
        words = [
            f"{_agg_words(a, first, ctx) if first else _aggregate(a) or code(a)}{_named(a, select)}"
            for a in _unique_nodes(aggs)
        ]
        out.append(
            Telling(f"work out {_join_words(words)} over all of them.", (), {"group", "select"})
        )

    having = select.args.get("having")
    if having is not None:
        bound = _count_bound(having.this)
        if bound and g is not None:
            text = f"keep only the {g.all(ctx, select)} with {bound} of them"
        elif g is not None:
            text = f"keep only the {g.all(ctx, select)} where {condition(having.this)}"
        else:
            text = f"keep only the groups where {condition(having.this)}"
        out.append(Telling(text + ".", (), {"having", "per_row"}))

    windows = [w for e in select.expressions for w in e.find_all(exp.Window)]
    if windows:
        words = [f"{_window(w)}{_named(w, select)}" for w in windows]
        out.append(Telling(f"work out {_join_words(words)}.", (), {"window"}))
    qualify = select.args.get("qualify")
    if qualify is not None:
        out.append(Telling(f"keep only the rows where {condition(qualify.this)}.", (), {"qualify"}))
    if select.args.get("group") is None and not aggs:
        shown = _join_words([_shown(e) for e in select.expressions])
        out.append(Telling(f"show {shown}.", (), {"select"}))
    if select.args.get("distinct") is not None:
        out.append(Telling("remove repeated rows.", (), {"distinct"}))
    order = _order_words(select, ctx)
    if order:
        out.append(Telling(f"sort the result by {order}.", (), {"order"}))
    limit = _limit_words(select)
    if limit:
        out.append(Telling(_lower(limit), (), {"limit"}))
    return out


def _within(path: Path, prefix: Path) -> bool:
    return path[: len(prefix)] == prefix


def assign(tellings: list[Telling], steps: list[Any]) -> None:
    """Which steps each telling tells: a part (CTE, side of a set operation) all the steps
    at its path and below; a clause its kinds at the query's path. A step no telling
    claims (a subquery's) goes with the next telling that has a step."""
    waiting: list[int] = []
    for i, step in enumerate(steps):
        path = getattr(step, "_path", None)
        found = None
        if path is not None:
            parts = [t for t in tellings if t.kinds is None and _within(path, t.path)]
            if parts:
                found = max(parts, key=lambda t: len(t.path))
            else:
                found = next(
                    (
                        t
                        for t in tellings
                        if t.kinds is not None and t.path == path and step.kind in t.kinds
                    ),
                    None,
                )
        if found is None:
            waiting.append(i)
            continue
        found.steps.extend([*waiting, i])
        waiting = []
    if waiting and tellings:
        tellings[-1].steps.extend(waiting)
    for t in tellings:
        t.steps.sort()


def narrate(
    sql: str, steps: list[Any], schema: Schema | None = None, strict: bool = False
) -> dict[str, Any] | None:
    """{purpose (None: not a recognised shape), steps: [{text, steps}]}."""
    try:
        tree = sqlglot.parse_one(sql, read="duckdb")
        ctx = Context(tree, schema)
        tellings = tell(tree, ctx)
        assign(tellings, steps)
        told = [t for t in tellings if t.steps]
        items = []
        for i, t in enumerate(told):
            lead = _connect(i, len(told))
            text = lead + t.text if lead else t.text[:1].upper() + t.text[1:]
            items.append({"text": text, "steps": t.steps})
        return {"purpose": purpose(tree, Context(tree, schema)), "steps": items}
    except Exception:  # noqa: BLE001 - a wording bug must never break the steps
        if strict:
            raise
        return None
