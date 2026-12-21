args = __import__('json').loads(input())
result = largest_rectangle(*args)
print(__import__('json').dumps(result, sort_keys=True))
