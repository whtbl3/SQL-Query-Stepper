args = __import__('json').loads(input())
result = bloom_replay(*args)
print(__import__('json').dumps(result, sort_keys=True))
