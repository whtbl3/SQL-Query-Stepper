def bloom_replay(operations, bit_count, hashes):
    bits, answers = 0, []
    for op, key in operations:
        positions = [(a * key + b) % bit_count for a, b in hashes]
        if op == "add":
            for p in positions:
                bits |= 1 << p
        else:
            answers.append(1 if all(bits >> p & 1 for p in positions) else 0)
    return answers


args = __import__("json").loads(input())
result = bloom_replay(*args)
print(__import__("json").dumps(result, sort_keys=True))
