def fitting_side(area):
    low, high = 0, area
    while low < high:
        mid = (low + high + 1) // 2
        if mid * mid <= area:
            low = mid
        else:
            high = mid - 1
    return low


args = __import__("json").loads(input())
result = fitting_side(*args)
print(__import__("json").dumps(result, sort_keys=True))
