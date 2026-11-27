from collections import deque
args = __import__('json').loads(input())
result = rate_limit(*args)
print(__import__('json').dumps(result, sort_keys=True))
