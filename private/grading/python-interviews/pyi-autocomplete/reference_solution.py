from bisect import bisect_left


def suggest(terms, prefixes, k):
    ordered = sorted(terms, key=lambda t: t["term"])
    words = [t["term"] for t in ordered]
    out = []
    for prefix in prefixes:
        start = bisect_left(words, prefix)
        end = start
        while end < len(words) and words[end].startswith(prefix):
            end += 1
        ranked = sorted(ordered[start:end], key=lambda t: (-t["freq"], t["term"]))
        out.append([t["term"] for t in ranked[:k]])
    return out


args = __import__("json").loads(input())
result = suggest(*args)
print(__import__("json").dumps(result, sort_keys=True))
