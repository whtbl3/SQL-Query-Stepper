from collections import OrderedDict


def replay_lru(capacity, operations):
    cache, out = OrderedDict(), []
    for op in operations:
        if op[0] == "get":
            if op[1] in cache:
                cache.move_to_end(op[1])
                out.append(cache[op[1]])
            else:
                out.append(-1)
        elif capacity > 0:
            cache[op[1]] = op[2]
            cache.move_to_end(op[1])
            if len(cache) > capacity:
                cache.popitem(last=False)
    return out


args = __import__("json").loads(input())
result = replay_lru(*args)
print(__import__("json").dumps(result, sort_keys=True))
