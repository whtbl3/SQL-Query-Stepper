args = __import__('json').loads(input())
result = partition_chain(*args)
print(__import__('json').dumps(result, sort_keys=True))
