def rectangle_totals(grid, queries):
    rows, cols = len(grid), len(grid[0]) if grid else 0
    p = [[0] * (cols + 1) for _ in range(rows + 1)]
    for r in range(rows):
        for c in range(cols):
            p[r + 1][c + 1] = grid[r][c] + p[r][c + 1] + p[r + 1][c] - p[r][c]
    return [p[r2 + 1][c2 + 1] - p[r1][c2 + 1] - p[r2 + 1][c1] + p[r1][c1] for r1, c1, r2, c2 in queries]


args = __import__("json").loads(input())
result = rectangle_totals(*args)
print(__import__("json").dumps(result, sort_keys=True))
