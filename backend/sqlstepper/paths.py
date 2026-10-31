"""Where a query sits in the user's tree (spec 012).

Steps are built from SQL text that sqlglot regenerates level by level, so positions in
the user's text are lost below the top. Regenerated text re-parses into the same tree
shape, so a query is found again by its path: (arg name, list index or None) from the root.
"""

from typing import Any

from sqlglot import exp

Path = tuple[tuple[str, int | None], ...]


def path_of(node: exp.Expression, root: exp.Expression) -> Path:
    """The path from `root` down to `node`, which must be inside `root`."""
    parts: list[tuple[str, int | None]] = []
    while node is not root:
        parent = node.parent
        if parent is None or node.arg_key is None:
            raise ValueError("node is not inside root")
        value = parent.args.get(node.arg_key)
        parts.append((node.arg_key, node.index if isinstance(value, list) else None))
        node = parent
    return tuple(reversed(parts))


def resolve(root: exp.Expression, path: Path) -> exp.Expression | None:
    """The node at `path`, or None when the tree has another shape there."""
    node: Any = root
    for key, index in path:
        if not isinstance(node, exp.Expression):
            return None
        value = node.args.get(key)
        if index is not None:
            if not isinstance(value, list) or index >= len(value):
                return None
            value = value[index]
        node = value
    return node if isinstance(node, exp.Expression) else None
