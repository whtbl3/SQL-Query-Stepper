def two_sum(nums, target):
    seen = {}
    for i, x in enumerate(nums):
        if target - x in seen:
            return [seen[target - x], i]
        seen[x] = i
    return []


nums = list(map(int, input().split()))
target = int(input())
print(*two_sum(nums, target))
