from bisect import bisect_left
args = __import__('json').loads(input())
result = suggest(*args)
print(__import__('json').dumps(result, sort_keys=True))
