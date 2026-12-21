def swap_bit_pairs(value):
    return ((value & 0xAAAAAAAA) >> 1) | ((value & 0x55555555) << 1)
