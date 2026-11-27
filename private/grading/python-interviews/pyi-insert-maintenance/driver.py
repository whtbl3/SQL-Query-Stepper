args = __import__('json').loads(input())
result = insert_window(*args)
print(__import__('json').dumps(result, sort_keys=True))
