args = __import__('json').loads(input())
result = swap_bit_pairs(*args)
print(__import__('json').dumps(result, sort_keys=True))
