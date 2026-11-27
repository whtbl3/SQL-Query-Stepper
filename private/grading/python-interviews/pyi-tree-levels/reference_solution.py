from collections import deque


def level_values(tree):
    if not tree:
        return []
    nodes = [[tree[0], None, None]]
    waiting, i = deque([nodes[0]]), 1
    while waiting and i < len(tree):
        parent = waiting.popleft()
        for side in (1, 2):
            if i < len(tree) and tree[i] is not None:
                child = [tree[i], None, None]
                parent[side] = child
                waiting.append(child)
            i += 1
    levels, level = [], [nodes[0]]
    while level:
        levels.append([node[0] for node in level])
        level = [child for node in level for child in node[1:] if child]
    return levels


args = __import__("json").loads(input())
result = level_values(*args)
print(__import__("json").dumps(result, sort_keys=True))
