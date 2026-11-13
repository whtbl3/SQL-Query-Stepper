---
schema_version: 1
title: "Coroutines with async and await"
description: "Run a coroutine and retrieve its result after awaiting it."
---

# Coroutines with async and await

## Waiting externally differs from computing

A network operation often spends time waiting for a response rather than using the CPU for calculation. Independent work could make progress during that wait.

`asyncio` organizes cooperative waiting. A **coroutine** can suspend while awaiting suitable work. `async def` defines a coroutine function, and `await` obtains the result of an awaitable.

```text
Work A runs
       ↓ reaches a yielding wait
Event loop may run other ready work
       ↓ A can resume
Work A continues
```

The **event loop** schedules ready tasks. In this lesson's normal use, they share an execution thread and must cooperate. CPU-heavy calculation does not automatically accelerate, and not every `await` necessarily suspends.

`asyncio.sleep(1)` simulates waiting without accessing a network, keeping the demonstration focused on execution order.

## Follow one execution

```python
import asyncio
async def fetch(name):
    await asyncio.sleep(1)
    return f"ready {name}"

async def main():
    print(await fetch("A"))
    print(await fetch("B"))

asyncio.run(main())
```

```text
ready A
ready B
```

In the example, asyncio.sleep(1) stands in for response time. await fetch("A") produces a value after A is ready. main prints A before reaching the line that calls B. We have two coroutines, and main still runs them sequentially.

## Creating a coroutine does not execute its body

Print markers reveal timing without measurement. Construction precedes the outside message; `asyncio.run` then executes the coroutine in a standalone program.

```python
import asyncio

async def work():
    print("body runs")
    return 10

job = work()
print("coroutine created")
print(asyncio.run(job))
```

```text
coroutine created
body runs
10
```

`coroutine created` precedes `body runs`. Creating and abandoning the object does not run background work and may trigger an unawaited-coroutine warning. Here it runs once and returns its result.

## Consecutive awaits can remain sequential

`main` awaits A before starting B. Two roughly one-second waits therefore take roughly two seconds plus overhead. Adding `async` alone does not make calls concurrent.

Calling `fetch("A")` creates a coroutine object without independently scheduling it. Awaiting it runs it within the awaiting workflow. Independent tasks, introduced next, allow overlap.

`asyncio.run(main())` manages an event loop for a standalone program. A notebook or host already running a loop may instead support top-level `await main()`. Do not nest `asyncio.run` inside a running loop in the same thread.

## Cooperative waits need compatible operations

`time.sleep()` and blocking synchronous I/O can still block the event-loop thread inside `async def`. Use an async library or an appropriate integration such as offloading blocking I/O to a thread.

CPU-bound work needs a separate execution decision. `asyncio` primarily helps coordinate waiting. Next we schedule independent tasks before waiting for their completion.
