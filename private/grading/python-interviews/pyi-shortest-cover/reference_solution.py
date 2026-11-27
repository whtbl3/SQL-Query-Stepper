from collections import Counter


def shortest_cover(text, required):
    if not required:
        return ""
    need, missing = Counter(required), len(required)
    best, left = None, 0
    for right, char in enumerate(text):
        if need[char] > 0:
            missing -= 1
        need[char] -= 1
        while missing == 0:
            if best is None or right - left + 1 < best[1] - best[0]:
                best = (left, right + 1)
            need[text[left]] += 1
            if need[text[left]] > 0:
                missing += 1
            left += 1
    return text[best[0]:best[1]] if best else ""


args = __import__("json").loads(input())
result = shortest_cover(*args)
print(__import__("json").dumps(result, sort_keys=True))
