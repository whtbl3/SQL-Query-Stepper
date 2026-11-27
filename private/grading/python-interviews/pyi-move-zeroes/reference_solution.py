def move_zeroes(nums):
    write = 0
    for x in nums:
        if x != 0:
            nums[write] = x
            write += 1
    for i in range(write, len(nums)):
        nums[i] = 0


nums = list(map(int, input().split()))
move_zeroes(nums)
print(*nums)
