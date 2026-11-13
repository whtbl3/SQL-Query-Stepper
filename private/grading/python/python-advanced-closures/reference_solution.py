def make_filter(minimum):
    def passes(score):
        return score >= minimum
    return passes
minimum = int(input())
scores = list(map(int, input().split()))
print(list(filter(make_filter(minimum), scores)))
