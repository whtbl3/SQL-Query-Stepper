def add_row(row, rows=None):
    if rows is None:
        rows = []
    rows.append(row)
    return rows
print(add_row(input()))
print(add_row(input()))
