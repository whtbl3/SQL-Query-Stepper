def has_divisible_run(values, divisor):
    first = {0: -1}
    total = 0
    for i, value in enumerate(values):
        total = (total + value) % divisor
        if total in first:
            if i - first[total] >= 2:
                return True
        else:
            first[total] = i
    return False


args = __import__("json").loads(input())
result = has_divisible_run(*args)
print(__import__("json").dumps(result, sort_keys=True))
