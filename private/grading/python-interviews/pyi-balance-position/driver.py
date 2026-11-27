args = __import__('json').loads(input())
result = balance_position(*args)
print(__import__('json').dumps(result, sort_keys=True))
