def connection_answers(n, operations):
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    answers = []
    for op, a, b in operations:
        if op == "link":
            parent[find(a)] = find(b)
        else:
            answers.append(1 if find(a) == find(b) else 0)
    return answers


args = __import__("json").loads(input())
result = connection_answers(*args)
print(__import__("json").dumps(result, sort_keys=True))
