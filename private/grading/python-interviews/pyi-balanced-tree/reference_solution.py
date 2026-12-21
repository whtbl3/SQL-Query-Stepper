def is_balanced(tree):
    kids, i, queue = {}, 1, [0] if tree else []
    while queue and i < len(tree):
        parent = queue.pop(0)
        for side in (0, 1):
            if i < len(tree) and tree[i] is not None:
                kids.setdefault(parent, [None, None])[side] = i
                queue.append(i)
            i += 1

    def height(node):
        if node is None:
            return 0
        left, right = kids.get(node, [None, None])
        a, b = height(left), height(right)
        if a < 0 or b < 0 or abs(a - b) > 1:
            return -1
        return 1 + max(a, b)

    return not tree or height(0) >= 0


args = __import__("json").loads(input())
result = is_balanced(*args)
print(__import__("json").dumps(result, sort_keys=True))
