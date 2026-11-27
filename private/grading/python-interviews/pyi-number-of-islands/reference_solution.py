def count_islands(grid):
    islands = 0
    for i in range(len(grid)):
        for j in range(len(grid[i])):
            if grid[i][j] != '1':
                continue
            islands += 1
            stack = [(i, j)]
            grid[i][j] = '0'
            while stack:
                a, b = stack.pop()
                for x, y in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                    if 0 <= x < len(grid) and 0 <= y < len(grid[x]) and grid[x][y] == '1':
                        grid[x][y] = '0'
                        stack.append((x, y))
    return islands


r = int(input())
grid = [list(input().strip()) for _ in range(r)]
print(count_islands(grid))
