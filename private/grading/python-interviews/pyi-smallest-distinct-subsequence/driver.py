args = __import__('json').loads(input())
result = smallest_distinct_subsequence(*args)
print(__import__('json').dumps(result, sort_keys=True))
