from collections import Counter
args = __import__('json').loads(input())
result = shortest_cover(*args)
print(__import__('json').dumps(result, sort_keys=True))
