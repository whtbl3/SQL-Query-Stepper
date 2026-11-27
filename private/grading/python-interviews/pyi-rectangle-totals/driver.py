args = __import__('json').loads(input())
result = rectangle_totals(*args)
print(__import__('json').dumps(result, sort_keys=True))
