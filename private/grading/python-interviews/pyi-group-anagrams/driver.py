from collections import defaultdict
words = input().split()
groups = sorted((sorted(group) for group in group_anagrams(words)))
for group in groups:
    print(*group)
