---
schema_version: 1
title: "Task Groups with asyncio.TaskGroup"
description: "Start tasks in a group and retrieve results after the group finishes."
---

# Task Groups with asyncio.TaskGroup

## Schedule independent work before waiting

The previous lesson completed A before starting B. Independent jobs can instead enter the schedule together, allowing their waiting periods to overlap.

A **Task** wraps a coroutine for event-loop scheduling. A `TaskGroup` owns a group of tasks within a scope and waits for them when leaving it.

```text
Enter TaskGroup
      ├── create B ── run / wait / resume ─┐
      └── create A ── run / wait / resume ─┤
                                           ↓
                             leave after tasks finish
                                           ↓
                                    read results
```

`async with` allows scope-management operations themselves to await. `group.create_task(...)` registers work. Keeping the task objects in a list allows later result retrieval in the chosen input order.

`sleep(0)` yields without a long delay. The example demonstrates scheduling mechanics rather than measuring network performance.

## Follow one execution

```python
import asyncio
async def fetch(name):
    await asyncio.sleep(0)
    return name.lower()

async def main():
    async with asyncio.TaskGroup() as group:
        tasks = [group.create_task(fetch(name)) for name in ["B", "A"]]
    for task in tasks:
        print(task.result())

asyncio.run(main())
```

```text
b
a
```

Inside async with, each create_task schedules a coroutine. We retain tasks in B, A order. When the block exits normally, they have completed. The following loop prints b then a in the retained order.

## Completed tasks remain inspectable

After successful group exit, task objects retain completion state and results. Separate names expose scheduling and result consumption distinctly.

```python
import asyncio

async def double(value):
    await asyncio.sleep(0)
    return value * 2

async def main():
    async with asyncio.TaskGroup() as group:
        first = group.create_task(double(3))
        second = group.create_task(double(4))
    print(first.done(), second.done())
    print(first.result(), second.result())

asyncio.run(main())
```

```text
True True
6 8
```

Both tasks are done before 6 and 8 are read. This follows from the group boundary, not accidental speed. The same ownership boundary works for genuinely waiting operations.

## Completion order differs from output order

Tasks are stored in B-then-A order. After successful group exit, iterating that list prints `b` then `a`, even if real I/O lets A finish earlier. Ordered presentation does not reveal completion order.

`task.result()` reads a completed result; premature access can raise `InvalidStateError`. Successful exit from the group establishes the needed completion boundary here.

## A task failure affects the group

A non-cancellation failure normally cancels remaining tasks, waits for them, and reports failures through exception-group behavior. `KeyboardInterrupt` and `SystemExit` have special handling. A TaskGroup does not simply ignore failed work and return every other result.

If independent failures should be tolerated, design explicit per-task error boundaries. Do not catch everything merely to make the group appear successful.

Creating millions of tasks at once still consumes resources. Batching or bounded concurrency controls load. Next we add time limits and cooperative cancellation.
