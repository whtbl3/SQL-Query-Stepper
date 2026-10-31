"""What the query is for, said as a person would (spec 030).

Built on the wording of `meaning.py`, by fixed rules over the user's parsed query: a
purpose sentence for the shapes recognised here (a list with conditions, a top-N, a total
over all rows, per-group counts and totals, two simple queries combined); None otherwise,
and the panel shows the plain summary instead. Names read as plain nouns ("big orders").
"""

from dataclasses import dataclass
from typing import Any

import sqlglot
from sqlglot import exp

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
        """customers → customers, order → orders; a CTE's name as it is."""
        return noun(table) if self.is_cte(table) else plural(noun(table))

    def thing(self, table: str) -> str:
        return singular(self.things(table))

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


def _bare(e: exp.Expression) -> exp.Expression:
    return e.this if isinstance(e, exp.Alias) else e


def _unqualified(node: exp.Expression) -> exp.Expression:
    """l.monetary → monetary: inside a purpose the table is already said."""
    return node.copy().transform(
        lambda n: exp.column(n.name) if isinstance(n, exp.Column) and n.table else n
    )


def _counted_noun(column: exp.Expression) -> str | None:
    """customer_id → customers: what counting an id column counts."""
    if isinstance(column, exp.Column) and column.name.lower().endswith("_id"):
        return plural(noun(column.name[:-3]))
    return None


def _output_phrases(
    select: exp.Select, g: Grouping, ctx: Context, each: str
) -> list[tuple[str, str]]:
    """Per output column of a grouped query: ("count", "the customers (named …)") or
    ("work out", "their total `monetary` (named …)")."""
    out = []
    for e in select.expressions:
        node = _bare(e)
        if any(node == k for k in g.keys):
            continue
        named = f" (named {code(e.alias)})" if isinstance(e, exp.Alias) else ""
        plain = strip_default(node)
        found = share(node)
        if _is_count_star(plain):
            out.append(("count", f"the {ctx.things(g.counted.table)}{named}"))
        elif isinstance(plain, exp.Count) and isinstance(plain.this, exp.Distinct):
            things = _counted_noun(plain.this.expressions[0]) if plain.this.expressions else None
            words = f"different {things}" if things else (_aggregate(plain) or code(plain))
            out.append(("work out", f"the number of {words.removeprefix('the number of ')}{named}"))
        elif isinstance(plain, exp.Count) and _counted_noun(plain.this):
            out.append(("count", f"the {_counted_noun(plain.this)}{named}"))
        elif found:
            part, percent = found
            name = next(
                (
                    code(o.alias)
                    for o in select.expressions
                    if isinstance(o, exp.Alias) and strip_default(o.this) == strip_default(part)
                ),
                None,
            ) or expression_words(_unqualified(strip_default(part))).removeprefix("the ")
            pct = " in percent" if percent else ""
            out.append(("work out", f"each {each}'s share of the overall {name}{pct}{named}"))
        elif isinstance(plain, exp.AggFunc) and _aggregate(plain):
            words = _aggregate(_unqualified(plain)) or ""
            if g.joined:
                words = "their " + words.removeprefix("the ")
            out.append(("work out", f"{words}{named}"))
        else:
            out.append(("work out", f"{expression_words(node)}{named}"))
    return out


def _verbs(phrases: list[tuple[str, str]]) -> str:
    """count A, work out B and C: phrases with the same verb after each other share it."""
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
    """ORDER BY a grouped column kept only to sort by: 'the segment's sort key'."""
    items = []
    for o in select.args["order"].expressions:
        target = o.this if isinstance(o, exp.Ordered) else o
        if any(target == h for h in helpers) and isinstance(target, exp.Column):
            words = f"the {each}'s {noun(target.name)}"
        else:
            words = column_noun(target, select, ctx)
        if isinstance(o, exp.Ordered) and o.args.get("desc"):
            words += ", highest first"
        items.append(words)
    return ", then by ".join(items)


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
            shown = [k for k in g.keys if any(_bare(e) == k for e in tree.expressions)]
            helpers = [k for k in g.keys if k not in shown]
            if not shown:
                shown, helpers = g.keys, []
            each = _join_words([column_noun(k, tree, ctx) for k in shown])
            phrases = _output_phrases(tree, g, ctx, each)
            text = f"For each {each}"
            joins = tree.args.get("joins") or []
            left = joins and (joins[0].side or "").upper() == "LEFT"
            if g.joined and left and srcs[0].table == g.key_table:
                # LEFT JOIN from the keys' table: groups with nothing to count stay.
                counted = next(
                    (
                        w.removeprefix("the ").split(" (named")[0]
                        for v, w in phrases
                        if v == "count"
                    ),
                    ctx.things(g.counted.table),
                )
                text += f" (including {plural(each)} with no {counted})"
            text += f", {_verbs(phrases)}" if phrases else ""
            if where is not None:
                text += f", counting only rows {_whose(where.this)}"
            parts = [text]
            if having is not None:
                bound = _count_bound(having.this)
                parts.append(
                    f"keep only the {plural(each)} with {bound} {ctx.things(g.counted.table)}"
                    if bound
                    else f"keep only the {plural(each)} where {condition(having.this)}"
                )
            if helpers and tree.args.get("order") is not None:
                tail = [f"sort by {_order_with_helpers(tree, helpers, each, ctx)}"]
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


def narrate(sql: str, schema: Schema | None = None, strict: bool = False) -> dict[str, Any] | None:
    """{purpose}: what the query is for; None for shapes the rules do not know."""
    try:
        tree = sqlglot.parse_one(sql, read="duckdb")
        return {"purpose": purpose(tree, Context(tree, schema))}
    except Exception:  # noqa: BLE001 - a wording bug must never break the steps
        if strict:
            raise
        return None
