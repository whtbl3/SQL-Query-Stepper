def smallest_distinct_subsequence(text):
    last = {char: i for i, char in enumerate(text)}
    stack, used = [], set()
    for i, char in enumerate(text):
        if char in used:
            continue
        while stack and stack[-1] > char and last[stack[-1]] > i:
            used.discard(stack.pop())
        stack.append(char)
        used.add(char)
    return "".join(stack)


args = __import__("json").loads(input())
result = smallest_distinct_subsequence(*args)
print(__import__("json").dumps(result, sort_keys=True))
