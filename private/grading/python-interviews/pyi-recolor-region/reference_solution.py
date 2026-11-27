def recolor_region(grid, start, new_color):
    r0, c0 = start
    old = grid[r0][c0]
    if old == new_color:
        return grid
    stack = [(r0, c0)]
    grid[r0][c0] = new_color
    while stack:
        r, c = stack.pop()
        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= nr < len(grid) and 0 <= nc < len(grid[0]) and grid[nr][nc] == old:
                grid[nr][nc] = new_color
                stack.append((nr, nc))
    return grid


args = __import__("json").loads(input())
result = recolor_region(*args)
print(__import__("json").dumps(result, sort_keys=True))
