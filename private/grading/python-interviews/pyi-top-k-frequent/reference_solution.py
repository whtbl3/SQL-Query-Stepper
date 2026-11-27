from collections import Counter


def top_k(nums, k):
    counts = Counter(nums)
    return sorted(counts, key=lambda v: (-counts[v], v))[:k]


nums = list(map(int, input().split()))
k = int(input())
print(*top_k(nums, k))
