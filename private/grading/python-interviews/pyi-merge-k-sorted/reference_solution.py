import heapq


def merge_k_sorted(lists):
    heap = [(values[0], i, 0) for i, values in enumerate(lists) if values]
    heapq.heapify(heap)
    merged = []
    while heap:
        value, i, j = heapq.heappop(heap)
        merged.append(value)
        if j + 1 < len(lists[i]):
            heapq.heappush(heap, (lists[i][j + 1], i, j + 1))
    return merged


args = __import__("json").loads(input())
result = merge_k_sorted(*args)
print(__import__("json").dumps(result, sort_keys=True))
