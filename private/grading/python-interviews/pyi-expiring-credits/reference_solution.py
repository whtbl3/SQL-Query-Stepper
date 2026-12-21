import heapq


def replay_credits(events):
    heap, out = [], []
    for event in events:
        t = event["t"]
        while heap and heap[0][0] <= t:
            heapq.heappop(heap)
        if event["op"] == "grant":
            if t < event["expires"]:
                heapq.heappush(heap, [event["expires"], event["id"], event["amount"]])
        elif event["op"] == "balance":
            out.append(sum(item[2] for item in heap))
        else:
            need = event["amount"]
            if sum(item[2] for item in heap) < need:
                out.append(0)
                continue
            while need:
                take = min(need, heap[0][2])
                heap[0][2] -= take
                need -= take
                if heap[0][2] == 0:
                    heapq.heappop(heap)
            out.append(1)
    return out


args = __import__("json").loads(input())
result = replay_credits(*args)
print(__import__("json").dumps(result, sort_keys=True))
