import heapq
args = __import__('json').loads(input())
result = merge_k_sorted(*args)
print(__import__('json').dumps(result, sort_keys=True))
