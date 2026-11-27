from collections import Counter
nums = list(map(int, input().split()))
k = int(input())
print(*top_k(nums, k))
