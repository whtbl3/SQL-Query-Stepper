def is_palindrome_chain(nodes, head):
    values, i = [], head
    while i != -1:
        values.append(nodes[i]["value"])
        i = nodes[i]["next"]
    return values == values[::-1]


args = __import__("json").loads(input())
result = is_palindrome_chain(*args)
print(__import__("json").dumps(result, sort_keys=True))
