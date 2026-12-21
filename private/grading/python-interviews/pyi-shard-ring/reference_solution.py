from bisect import bisect_left


def route_keys(shards, events, ring_size):
    owners = {s["name"]: list(s["tokens"]) for s in shards}
    ring = sorted((t, name) for name, tokens in owners.items() for t in tokens)
    out = []
    for event in events:
        if event["op"] == "join":
            owners[event["name"]] = list(event["tokens"])
        elif event["op"] == "leave":
            owners.pop(event["name"], None)
        else:
            if not ring:
                out.append(None)
                continue
            i = bisect_left(ring, (event["key"] % ring_size, ""))
            out.append(ring[i % len(ring)][1])
            continue
        ring = sorted((t, name) for name, tokens in owners.items() for t in tokens)
    return out


args = __import__("json").loads(input())
result = route_keys(*args)
print(__import__("json").dumps(result, sort_keys=True))
