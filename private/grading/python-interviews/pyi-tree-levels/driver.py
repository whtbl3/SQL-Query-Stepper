from collections import deque
args = __import__('json').loads(input())
result = level_values(*args)
print(__import__('json').dumps(result, sort_keys=True))
