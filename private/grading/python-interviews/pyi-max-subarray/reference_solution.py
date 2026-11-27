def max_subarray(nums):
    current = best = nums[0]
    for x in nums[1:]:
        current = max(x, current + x)
        best = max(best, current)
    return best


nums = list(map(int, input().split()))
print(max_subarray(nums))
