def balance_position(values):
    total, left = sum(values), 0
    for i, value in enumerate(values):
        if left == total - left - value:
            return i
        left += value
    return -1


args = __import__("json").loads(input())
result = balance_position(*args)
print(__import__("json").dumps(result, sort_keys=True))
