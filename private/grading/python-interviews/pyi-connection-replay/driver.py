args = __import__('json').loads(input())
result = connection_answers(*args)
print(__import__('json').dumps(result, sort_keys=True))
