def swap_bit_pairs(value):
    return ((value & 0xAAAAAAAA) >> 1) | ((value & 0x55555555) << 1)


args = __import__("json").loads(input())
result = swap_bit_pairs(*args)
print(__import__("json").dumps(result, sort_keys=True))
