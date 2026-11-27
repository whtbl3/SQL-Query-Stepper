n = int(input())
intervals = [list(map(int, input().split())) for _ in range(n)]
for start, end in merge(intervals):
    print(start, end)
