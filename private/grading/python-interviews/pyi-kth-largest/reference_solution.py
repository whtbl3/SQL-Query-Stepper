import heapq


def kth_largest(values, k):
    heap = []
    for value in values:
        heapq.heappush(heap, value)
        if len(heap) > k:
            heapq.heappop(heap)
    return heap[0]


args = __import__("json").loads(input())
result = kth_largest(*args)
print(__import__("json").dumps(result, sort_keys=True))
