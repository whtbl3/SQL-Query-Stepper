from bisect import bisect_right
args = __import__('json').loads(input())
result = settings_at(*args)
print(__import__('json').dumps(result, sort_keys=True))
