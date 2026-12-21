def best_circular_total(values):
    best = worst = current_best = current_worst = values[0]
    for value in values[1:]:
        current_best = max(value, current_best + value)
        current_worst = min(value, current_worst + value)
        best = max(best, current_best)
        worst = min(worst, current_worst)
    total = sum(values)
    return best if best < 0 else max(best, total - worst)


args = __import__("json").loads(input())
result = best_circular_total(*args)
print(__import__("json").dumps(result, sort_keys=True))
