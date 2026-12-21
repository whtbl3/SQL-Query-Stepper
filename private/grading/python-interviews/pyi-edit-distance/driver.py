args = __import__('json').loads(input())
result = edit_distance(*args)
print(__import__('json').dumps(result, sort_keys=True))
