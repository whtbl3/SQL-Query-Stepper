import heapq


def execution_order(tasks, dependencies):
    after = {task: set() for task in tasks}
    for a, b in dependencies:
        after[a].add(b)
    waiting = {task: 0 for task in tasks}
    for a in after:
        for b in after[a]:
            waiting[b] += 1
    ready = [task for task in tasks if waiting[task] == 0]
    heapq.heapify(ready)
    order = []
    while ready:
        task = heapq.heappop(ready)
        order.append(task)
        for b in after[task]:
            waiting[b] -= 1
            if waiting[b] == 0:
                heapq.heappush(ready, b)
    return order if len(order) == len(tasks) else []


args = __import__("json").loads(input())
result = execution_order(*args)
print(__import__("json").dumps(result, sort_keys=True))
