args = __import__('json').loads(input())
result = best_circular_total(*args)
print(__import__('json').dumps(result, sort_keys=True))
