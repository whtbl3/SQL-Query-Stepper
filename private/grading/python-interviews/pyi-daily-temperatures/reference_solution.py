def wait_days(temps):
    out = [0] * len(temps)
    stack = []
    for i, t in enumerate(temps):
        while stack and temps[stack[-1]] < t:
            day = stack.pop()
            out[day] = i - day
        stack.append(i)
    return out


temps = list(map(int, input().split()))
print(*wait_days(temps))
