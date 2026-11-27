args = __import__('json').loads(input())
result = missing_identifier(*args)
print(__import__('json').dumps(result, sort_keys=True))
