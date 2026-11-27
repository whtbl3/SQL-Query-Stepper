def differing_bits(left, right):
    x, count = left ^ right, 0
    while x:
        x &= x - 1
        count += 1
    return count
