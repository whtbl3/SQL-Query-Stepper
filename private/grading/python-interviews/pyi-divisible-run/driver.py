args = __import__('json').loads(input())
result = has_divisible_run(*args)
print(__import__('json').dumps(result, sort_keys=True))
