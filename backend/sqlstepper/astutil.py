"""Small AST helpers shared by the step modules."""

from collections.abc import Iterator

from sqlglot import exp

SUBQUERY_NODES = (exp.Subquery, exp.Exists, exp.Select)


def find_outside_subqueries(node: exp.Expression, *types: type) -> Iterator[exp.Expression]:
    """Like `node.find_all(*types)`, without looking inside subqueries: an aggregate or
    window there belongs to the subquery, not to the query around it."""
    for n in node.walk(prune=lambda n: n is not node and isinstance(n, SUBQUERY_NODES)):
        if isinstance(n, types) and (n is node or not isinstance(n, SUBQUERY_NODES)):
            yield n
