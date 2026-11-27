from collections import deque
args = __import__('json').loads(input())
result = mirror_tree(*args)
print(__import__('json').dumps(result, sort_keys=True))
