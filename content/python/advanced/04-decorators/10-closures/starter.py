def make_filter(minimum):
    pass  # TODO
minimum = int(input())
scores = list(map(int, input().split()))
print(list(filter(make_filter(minimum), scores)))
