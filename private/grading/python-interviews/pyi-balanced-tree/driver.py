args = __import__('json').loads(input())
result = is_balanced(*args)
print(__import__('json').dumps(result, sort_keys=True))
