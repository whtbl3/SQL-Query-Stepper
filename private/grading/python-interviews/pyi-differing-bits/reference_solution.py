def differing_bits(left, right):
    x, count = left ^ right, 0
    while x:
        x &= x - 1
        count += 1
    return count


args = __import__("json").loads(input())
result = differing_bits(*args)
print(__import__("json").dumps(result, sort_keys=True))
