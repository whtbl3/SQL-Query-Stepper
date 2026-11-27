def reading_bounds(readings, target):
    def first_at_least(value):
        low, high = 0, len(readings)
        while low < high:
            mid = (low + high) // 2
            if readings[mid] < value:
                low = mid + 1
            else:
                high = mid
        return low

    start = first_at_least(target)
    if start == len(readings) or readings[start] != target:
        return [-1, -1]
    return [start, first_at_least(target + 1) - 1]
