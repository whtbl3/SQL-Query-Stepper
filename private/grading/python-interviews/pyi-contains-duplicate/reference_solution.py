def contains_duplicate(nums):
    return len(set(nums)) < len(nums)


nums = list(map(int, input().split()))
print(contains_duplicate(nums))
