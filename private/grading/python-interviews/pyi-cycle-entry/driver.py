args = __import__('json').loads(input())
result = cycle_entry(*args)
print(__import__('json').dumps(result, sort_keys=True))
