import heapq
args = __import__('json').loads(input())
result = min_merge_cost(*args)
print(__import__('json').dumps(result, sort_keys=True))
