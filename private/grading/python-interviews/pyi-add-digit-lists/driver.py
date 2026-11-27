args = __import__('json').loads(input())
result = add_digit_lists(*args)
print(__import__('json').dumps(result, sort_keys=True))
