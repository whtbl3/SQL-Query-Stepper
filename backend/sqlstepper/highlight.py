"""The part of the user's SQL each step runs (spec 012).

Every step knows the path of its query in the user's tree (`paths.py`). Here the user's
text is parsed once more, with positions: sqlglot gives leaf nodes (identifiers,
literals, function names, stars) their offsets, and its tokenizer gives every token's
type and offsets (comments are not tokens). A clause's span runs from its keyword (the
last keyword of its kind between the previous leaf and its first leaf) to the last token
before the next clause keyword, or the parenthesis closing its query. When a span cannot
be found, that part is left out: no highlight is better than a wrong one.

Spans are [start, end) in code points of the user's text.
"""

import bisect
from collections import defaultdict
from typing import Any

import sqlglot
from sqlglot import exp
from sqlglot.dialects.duckdb import DuckDB
from sqlglot.errors import SqlglotError
from sqlglot.tokens import Token, TokenType

from sqlstepper.astutil import find_outside_subqueries
from sqlstepper.paths import resolve
from sqlstepper.window import find_windows, group_windows

Span = list[int]

T = TokenType
_JOIN_LEADS = {
    T.JOIN,
    T.LEFT,
    T.RIGHT,
    T.FULL,
    T.INNER,
    T.OUTER,
    T.CROSS,
    T.NATURAL,
    T.COMMA,
}
_SET_OPERATORS = {T.UNION, T.INTERSECT, T.EXCEPT}
# Tokens that start another clause: a clause's text ends before them.
_CLAUSES = {
    T.FROM,
    T.WHERE,
    T.GROUP_BY,
    T.HAVING,
    T.QUALIFY,
    T.WINDOW,
    T.ORDER_BY,
    T.LIMIT,
    T.OFFSET,
    T.SEMICOLON,
    *_SET_OPERATORS,
    *(_JOIN_LEADS - {T.COMMA, T.OUTER}),
}


class _Text:
    """The user's text with its tokens and the positions of the tree's leaves."""

    def __init__(self, sql: str, tree: exp.Expression) -> None:
        self.tokens: list[Token] = DuckDB().tokenize(sql)
        self.starts = [t.start for t in self.tokens]
        self.tree = tree

    def token_at(self, offset: int) -> int:
        """Index of the token holding `offset`."""
        return max(bisect.bisect_right(self.starts, offset) - 1, 0)

    def leaves(self, nodes: list[exp.Expression]) -> tuple[int, int] | None:
        """First start and last end (inclusive) of the positioned leaves of `nodes`."""
        found = [
            (n.meta["start"], n.meta["end"])
            for node in nodes
            for n in node.walk()
            if "start" in n.meta and "end" in n.meta
        ]
        if not found:
            return None
        return min(s for s, _ in found), max(e for _, e in found)

    def previous_end(self, offset: int) -> int:
        """End of the last leaf anywhere in the tree that ends before `offset`."""
        ends = [
            n.meta["end"] for n in self.tree.walk() if "end" in n.meta and n.meta["end"] < offset
        ]
        return max(ends, default=-1)

    def span(
        self,
        nodes: list[exp.Expression],
        leads: set[TokenType] | None,
        stops: set[TokenType] = _CLAUSES,
    ) -> Span | None:
        """From the lead keyword before `nodes` (or their first leaf, when `leads` is
        None) to the last token before a stop token or an unmatched `)`."""
        found = self.leaves(nodes)
        if found is None:
            return None
        first, last = found
        start = self.token_at(first)
        if leads is not None:
            before = self.previous_end(first)
            gap = range(self.token_at(before) + 1 if before >= 0 else 0, start)
            at = [i for i in gap if self.tokens[i].token_type in leads]
            if not at:
                return None
            start = at[-1]
            # Keywords of more than one word: LEFT OUTER JOIN.
            while start > 0 and self.tokens[start - 1].token_type in leads - {T.COMMA, T.L_PAREN}:
                if start - 1 not in gap:
                    break
                start -= 1
        end = self.token_at(last)
        depth = sum(
            1 if t.token_type == T.L_PAREN else -1 if t.token_type == T.R_PAREN else 0
            for t in self.tokens[start : end + 1]
        )
        while end + 1 < len(self.tokens):
            kind = self.tokens[end + 1].token_type
            if kind == T.R_PAREN:
                if depth <= 0:
                    break
                depth -= 1
            elif kind == T.L_PAREN:
                depth += 1
            elif depth <= 0 and (leads is None or kind in stops):
                # An expression (no lead keyword) ends with its last leaf, once its
                # parentheses are closed; a clause runs on to the next clause.
                break
            end += 1
        return [self.tokens[start].start, self.tokens[end].end + 1]

    def query(self, node: exp.Expression) -> Span | None:
        """A whole query (a CTE body, a subquery, a part of a set operation), with the
        parentheses around it."""
        if isinstance(node, exp.Subquery):
            return self.query(node.this)
        if isinstance(node, exp.SetOperation):
            left, right = self.query(node.this), self.query(node.expression)
            if left is None or right is None:
                return None
            span = [left[0], right[1]]
        elif isinstance(node, exp.Select):
            parts = [v for k, v in node.args.items() if v and k != "with_"]
            nodes = [n for v in parts for n in (v if isinstance(v, list) else [v])]
            span = self.span(nodes, {T.SELECT}, {T.SEMICOLON, *_SET_OPERATORS})
            if span is None:
                return None
        else:
            return None
        return self.with_parentheses(span)

    def with_parentheses(self, span: Span) -> Span:
        before = self.token_at(span[0]) - 1
        after = self.token_at(span[1] - 1) + 1
        if (
            before >= 0
            and after < len(self.tokens)
            and self.tokens[before].token_type == T.L_PAREN
            and self.tokens[after].token_type == T.R_PAREN
        ):
            return [self.tokens[before].start, self.tokens[after].end + 1]
        return span


def _clause(text: _Text, select: exp.Expression, step: Any, joins: int) -> list[Span | None]:
    """The step's own text: the clause it runs, in the query `select`."""
    kind = step.kind
    args = select.args
    if kind == "from" and args.get("from_"):
        return [text.span([args["from_"]], {T.FROM}, _CLAUSES | {T.COMMA})]
    if kind == "join":
        all_joins = args.get("joins") or []
        if joins < len(all_joins):
            return [text.span([all_joins[joins]], _JOIN_LEADS)]
        return []
    if kind in ("where", "group", "having", "qualify") and args.get(kind):
        leads = {
            "where": {T.WHERE},
            "group": {T.GROUP_BY},
            "having": {T.HAVING},
            "qualify": {T.QUALIFY},
        }[kind]
        return [text.span([args[kind]], leads)]
    if kind == "select":
        return [text.span(list(select.expressions), {T.SELECT}, _CLAUSES)]
    if kind == "distinct" and args.get("distinct"):
        return [_distinct(text, select)]
    if kind == "order" and args.get("order"):
        return [text.span([args["order"]], {T.ORDER_BY})]
    if kind == "limit":
        nodes = [args[a] for a in ("limit", "offset") if args.get(a)]
        return [text.span(nodes, {T.LIMIT, T.OFFSET})] if nodes else []
    return []


def _distinct(text: _Text, select: exp.Expression) -> Span | None:
    """The word DISTINCT (with ON (…), when there is one)."""
    select_span = text.span(list(select.expressions), {T.SELECT})
    if select_span is None:
        return None
    i = text.token_at(select_span[0])
    while i < len(text.tokens) and text.tokens[i].token_type != T.DISTINCT:
        i += 1
    if i == len(text.tokens):
        return None
    on = select.args["distinct"].args.get("on")
    if on is not None:
        found = text.span([on], None)
        if found is not None:
            return [text.tokens[i].start, found[1]]
    return [text.tokens[i].start, text.tokens[i].end + 1]


def _operator(text: _Text, node: exp.SetOperation) -> Span | None:
    """UNION / INTERSECT / EXCEPT (with ALL or DISTINCT) between the two sides."""
    left, right = text.query(node.this), text.query(node.expression)
    if left is None or right is None:
        return None
    for i in range(text.token_at(left[1] - 1) + 1, text.token_at(right[0])):
        if text.tokens[i].token_type in _SET_OPERATORS:
            end = i
            if i + 1 < len(text.tokens) and text.tokens[i + 1].token_type in (T.ALL, T.DISTINCT):
                end = i + 1
            return [text.tokens[i].start, text.tokens[end].end + 1]
    return None


def _aggregates(text: _Text, select: exp.Expression) -> list[Span | None]:
    """Aggregates the GROUP BY step computes: outside subqueries, in SELECT, HAVING,
    QUALIFY and ORDER BY."""
    places = [*select.expressions] + [
        select.args[a] for a in ("having", "qualify", "order") if select.args.get(a)
    ]
    return [
        text.span([n], None)
        for place in places
        for n in find_outside_subqueries(place, exp.AggFunc)
        if not isinstance(n.parent, exp.Window)
    ]


def _windows(text: _Text, select: exp.Expression, k: int) -> list[Span | None]:
    """The window functions of the k-th window step."""
    if not isinstance(select, exp.Select):
        return []
    groups = group_windows(find_windows(select))
    if k >= len(groups):
        return []
    return [text.span([fn.node], None) for fn in groups[k].functions]


def _outer_columns(text: _Text, holder: exp.Expression, refs: list[str]) -> list[Span | None]:
    """Columns of a correlated subquery that read the outer row."""
    wanted = {r.lower() for r in refs}
    return [
        text.span([c], None)
        for c in holder.find_all(exp.Column)
        if exp.column(c.name, table=c.table or None).sql().lower() in wanted
    ]


def _spans(spans: list[Span | None]) -> list[Span]:
    return [s for s in spans if s is not None]


def add_highlights(sql: str, steps: list[Any]) -> None:
    """Set each step's `highlight` = {main, reads, context}: spans of the user's text."""
    try:
        tree = sqlglot.parse_one(sql, read="duckdb")
        text = _Text(sql, tree)
    except SqlglotError:
        return
    joins: dict[tuple, int] = defaultdict(int)
    windows: dict[tuple, int] = defaultdict(int)
    for step in steps:
        path = getattr(step, "_path", None)
        node = resolve(tree, path) if path is not None else None
        if node is None:
            continue
        main: list[Span | None] = []
        reads: list[Span | None] = []
        context: list[Span | None] = []
        if step.kind == "per_row":
            # EXISTS (…), or the parentheses of an IN / scalar subquery.
            main = [text.span([node], {T.EXISTS} if isinstance(node, exp.Exists) else {T.L_PAREN})]
            reads = _outer_columns(text, node, (step.detail or {}).get("outer_refs") or [])
        elif step.kind in ("setop", "iterations") and isinstance(node, exp.SetOperation):
            main = [_operator(text, node)]
            reads = [text.query(node.this), text.query(node.expression)]
        elif step.kind == "window":
            main = _windows(text, node, windows[path])
            windows[path] += 1
        else:
            main = _clause(text, node, step, joins[path])
            if step.kind == "join":
                joins[path] += 1
            if step.kind == "group":
                reads = _aggregates(text, node)
                # A total over all rows has no GROUP BY: its own part is its aggregates.
                if not main:
                    main, reads = reads, []
        if step.scope is not None and step.kind != "per_row":
            context = [text.query(node)]
        highlight = {"main": _spans(main), "reads": _spans(reads), "context": _spans(context)}
        if highlight["main"] or highlight["reads"]:
            step.highlight = highlight
