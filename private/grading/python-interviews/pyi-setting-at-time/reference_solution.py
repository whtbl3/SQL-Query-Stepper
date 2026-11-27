from bisect import bisect_right


def settings_at(versions, queries):
    by_key = {}
    for v in versions:
        by_key.setdefault(v["key"], []).append((v["t"], v["value"]))
    times = {}
    for key, items in by_key.items():
        items.sort(key=lambda item: item[0])
        times[key] = [t for t, _ in items]
    out = []
    for q in queries:
        items = by_key.get(q["key"], [])
        i = bisect_right(times.get(q["key"], []), q["t"])
        out.append(items[i - 1][1] if i else None)
    return out


args = __import__("json").loads(input())
result = settings_at(*args)
print(__import__("json").dumps(result, sort_keys=True))
