args = __import__('json').loads(input())
result = network_components(*args)
print(__import__('json').dumps(result, sort_keys=True))
