def is_palindrome_chain(nodes, head):
    values, i = [], head
    while i != -1:
        values.append(nodes[i]["value"])
        i = nodes[i]["next"]
    return values == values[::-1]
