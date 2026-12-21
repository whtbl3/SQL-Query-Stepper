args = __import__('json').loads(input())
result = differing_bits(*args)
print(__import__('json').dumps(result, sort_keys=True))
