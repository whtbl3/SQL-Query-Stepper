import heapq
args = __import__('json').loads(input())
result = execution_order(*args)
print(__import__('json').dumps(result, sort_keys=True))
