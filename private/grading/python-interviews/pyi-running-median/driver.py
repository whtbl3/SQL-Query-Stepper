import heapq
args = __import__('json').loads(input())
result = running_medians(*args)
print(__import__('json').dumps([float(x) for x in result], sort_keys=True))
