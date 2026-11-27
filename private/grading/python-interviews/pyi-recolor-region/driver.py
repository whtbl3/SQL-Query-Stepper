args = __import__('json').loads(input())
result = recolor_region(*args)
print(__import__('json').dumps(result, sort_keys=True))
