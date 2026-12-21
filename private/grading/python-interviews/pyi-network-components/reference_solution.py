def network_components(n, edges):
    links = [[] for _ in range(n)]
    for a, b in edges:
        links[a].append(b)
        links[b].append(a)
    seen, groups = [False] * n, []
    for start in range(n):
        if seen[start]:
            continue
        seen[start] = True
        stack, group = [start], []
        while stack:
            node = stack.pop()
            group.append(node)
            for other in links[node]:
                if not seen[other]:
                    seen[other] = True
                    stack.append(other)
        groups.append(sorted(group))
    return groups


args = __import__("json").loads(input())
result = network_components(*args)
print(__import__("json").dumps(result, sort_keys=True))
