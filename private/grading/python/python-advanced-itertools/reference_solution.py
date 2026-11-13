from itertools import batched, chain
first = input().split()
second = input().split()
for batch in batched(chain(first, second), 2):
    print(" ".join(batch))

