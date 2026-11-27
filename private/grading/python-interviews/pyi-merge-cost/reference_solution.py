import heapq


def min_merge_cost(sizes):
    heap = list(sizes)
    heapq.heapify(heap)
    total = 0
    while len(heap) > 1:
        merged = heapq.heappop(heap) + heapq.heappop(heap)
        total += merged
        heapq.heappush(heap, merged)
    return total


args = __import__("json").loads(input())
result = min_merge_cost(*args)
print(__import__("json").dumps(result, sort_keys=True))
