from collections import deque


def rate_limit(events, limit, window):
    recent, flags = {}, []
    for event in events:
        times = recent.setdefault(event["client"], deque())
        while times and times[0] <= event["t"] - window:
            times.popleft()
        if len(times) < limit:
            times.append(event["t"])
            flags.append(1)
        else:
            flags.append(0)
    return flags


args = __import__("json").loads(input())
result = rate_limit(*args)
print(__import__("json").dumps(result, sort_keys=True))
