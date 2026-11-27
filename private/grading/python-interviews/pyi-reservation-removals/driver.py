args = __import__('json').loads(input())
result = min_removals(*args)
print(__import__('json').dumps(result, sort_keys=True))
