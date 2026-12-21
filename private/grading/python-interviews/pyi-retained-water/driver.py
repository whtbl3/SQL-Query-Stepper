args = __import__('json').loads(input())
result = trapped_water(*args)
print(__import__('json').dumps(result, sort_keys=True))
