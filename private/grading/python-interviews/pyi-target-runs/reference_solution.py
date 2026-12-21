from collections import Counter


def count_target_runs(movements, target):
    seen, total, runs = Counter({0: 1}), 0, 0
    for value in movements:
        total += value
        runs += seen[total - target]
        seen[total] += 1
    return runs


args = __import__("json").loads(input())
result = count_target_runs(*args)
print(__import__("json").dumps(result, sort_keys=True))
