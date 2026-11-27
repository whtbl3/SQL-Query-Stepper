r = int(input())
grid = [list(input().strip()) for _ in range(r)]
print(count_islands(grid))
