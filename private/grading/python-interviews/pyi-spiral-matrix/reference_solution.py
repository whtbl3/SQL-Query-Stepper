def spiral(matrix):
    out = []
    top, bottom, left, right = 0, len(matrix) - 1, 0, len(matrix[0]) - 1
    while top <= bottom and left <= right:
        out += matrix[top][left:right + 1]
        top += 1
        out += [matrix[i][right] for i in range(top, bottom + 1)]
        right -= 1
        if top <= bottom:
            out += matrix[bottom][left:right + 1][::-1]
            bottom -= 1
        if left <= right:
            out += [matrix[i][left] for i in range(bottom, top - 1, -1)]
            left += 1
    return out


r, c = map(int, input().split())
matrix = [list(map(int, input().split())) for _ in range(r)]
print(*spiral(matrix))
