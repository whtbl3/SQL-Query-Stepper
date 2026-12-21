import heapq


def running_medians(values):
    low, high, out = [], [], []
    for value in values:
        if low and value > -low[0]:
            heapq.heappush(high, value)
        else:
            heapq.heappush(low, -value)
        if len(low) > len(high) + 1:
            heapq.heappush(high, -heapq.heappop(low))
        elif len(high) > len(low):
            heapq.heappush(low, -heapq.heappop(high))
        if len(low) > len(high):
            out.append(float(-low[0]))
        else:
            out.append((-low[0] + high[0]) / 2)
    return out


args = __import__("json").loads(input())
result = running_medians(*args)
print(__import__("json").dumps([float(x) for x in result], sort_keys=True))
