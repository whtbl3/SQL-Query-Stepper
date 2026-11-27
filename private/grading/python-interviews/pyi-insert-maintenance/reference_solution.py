def insert_window(schedule, window):
    start, end = window
    out, i = [], 0
    while i < len(schedule) and schedule[i][1] < start:
        out.append(schedule[i])
        i += 1
    while i < len(schedule) and schedule[i][0] <= end:
        start = min(start, schedule[i][0])
        end = max(end, schedule[i][1])
        i += 1
    out.append([start, end])
    return out + schedule[i:]


args = __import__("json").loads(input())
result = insert_window(*args)
print(__import__("json").dumps(result, sort_keys=True))
