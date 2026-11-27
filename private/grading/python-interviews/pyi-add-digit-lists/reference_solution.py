def add_digit_lists(left, right):
    out, carry, i = [], 0, 0
    while i < len(left) or i < len(right) or carry:
        total = carry + (left[i] if i < len(left) else 0) + (right[i] if i < len(right) else 0)
        out.append(total % 10)
        carry = total // 10
        i += 1
    return out


args = __import__("json").loads(input())
result = add_digit_lists(*args)
print(__import__("json").dumps(result, sort_keys=True))
