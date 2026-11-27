args = __import__('json').loads(input())
result = flatten_record(*args)
print(__import__('json').dumps(result, sort_keys=True))
