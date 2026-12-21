import heapq
args = __import__('json').loads(input())
result = kth_largest(*args)
print(__import__('json').dumps(result, sort_keys=True))
