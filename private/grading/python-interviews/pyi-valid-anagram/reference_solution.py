from collections import Counter


def is_anagram(a, b):
    return Counter(a) == Counter(b)


a = input().strip()
b = input().strip()
print(is_anagram(a, b))
