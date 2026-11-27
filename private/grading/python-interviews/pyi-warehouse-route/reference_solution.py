from collections import deque


def shortest_route(grid, start, finish):
    rows, cols = len(grid), len(grid[0])
    (sr, sc), (fr, fc) = start, finish
    if grid[sr][sc] or grid[fr][fc]:
        return -1
    dist = {(sr, sc): 0}
    queue = deque([(sr, sc)])
    while queue:
        r, c = queue.popleft()
        if (r, c) == (fr, fc):
            return dist[(r, c)]
        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= nr < rows and 0 <= nc < cols and not grid[nr][nc] and (nr, nc) not in dist:
                dist[(nr, nc)] = dist[(r, c)] + 1
                queue.append((nr, nc))
    return -1


args = __import__("json").loads(input())
result = shortest_route(*args)
print(__import__("json").dumps(result, sort_keys=True))
