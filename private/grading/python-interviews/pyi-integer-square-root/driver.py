args = __import__('json').loads(input())
result = fitting_side(*args)
print(__import__('json').dumps(result, sort_keys=True))
