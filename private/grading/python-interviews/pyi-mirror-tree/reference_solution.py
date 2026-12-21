from collections import deque


def mirror_tree(tree):
    if not tree:
        return []
    root = [tree[0], None, None]
    waiting, i = deque([root]), 1
    while waiting and i < len(tree):
        parent = waiting.popleft()
        for side in (1, 2):
            if i < len(tree) and tree[i] is not None:
                parent[side] = [tree[i], None, None]
                waiting.append(parent[side])
            i += 1
    out, queue = [], deque([root])
    while queue:
        node = queue.popleft()
        if node is None:
            out.append(None)
            continue
        out.append(node[0])
        queue.append(node[2])
        queue.append(node[1])
    while out and out[-1] is None:
        out.pop()
    return out


args = __import__("json").loads(input())
result = mirror_tree(*args)
print(__import__("json").dumps(result, sort_keys=True))
