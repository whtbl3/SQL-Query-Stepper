def partition_chain(nodes, head, pivot):
    before, after = [], []
    i = head
    while i != -1:
        (before if nodes[i]["value"] < pivot else after).append(i)
        i = nodes[i]["next"]
    order = before + after
    for a, b in zip(order, order[1:] + [-1]):
        nodes[a]["next"] = b
    values, i = [], order[0] if order else -1
    while i != -1:
        values.append(nodes[i]["value"])
        i = nodes[i]["next"]
    return values


args = __import__("json").loads(input())
result = partition_chain(*args)
print(__import__("json").dumps(result, sort_keys=True))
