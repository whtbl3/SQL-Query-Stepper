args = __import__('json').loads(input())
result = reading_bounds(*args)
print(__import__('json').dumps(result, sort_keys=True))
