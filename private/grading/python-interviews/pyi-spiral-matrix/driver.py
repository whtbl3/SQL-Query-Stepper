r, c = map(int, input().split())
matrix = [list(map(int, input().split())) for _ in range(r)]
print(*spiral(matrix))
