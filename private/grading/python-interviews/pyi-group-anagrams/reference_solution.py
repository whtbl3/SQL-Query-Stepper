from collections import defaultdict


def group_anagrams(words):
    groups = defaultdict(list)
    for word in words:
        groups[''.join(sorted(word))].append(word)
    return list(groups.values())


words = input().split()
groups = sorted(sorted(group) for group in group_anagrams(words))
for group in groups:
    print(*group)
