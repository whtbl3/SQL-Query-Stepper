from collections import deque
args = __import__('json').loads(input())
result = shortest_route(*args)
print(__import__('json').dumps(result, sort_keys=True))
