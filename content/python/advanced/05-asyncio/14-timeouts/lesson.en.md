---
schema_version: 1
title: "Timeouts and Cancellation"
description: "Set a deadline and clean up when a task is cancelled."
---

# Timeouts and Cancellation

## Waiting needs a limit

A task may wait indefinitely for a response or condition that never arrives. A timeout expresses when the caller should stop waiting and how cleanup occurs.

`asyncio.timeout(...)` creates a deadline scope. Expiration requests cancellation of the current task. On leaving that scope, timeout-driven cancellation becomes `TimeoutError` for the caller.

```text
Enter timeout scope
        ↓
Await work
        ↓ deadline expires
Cancellation reaches the task
        ↓
finally performs cleanup
        ↓ leave scope
Caller receives TimeoutError
```

The sample waits on an unset event, so work has no natural completion. A zero timeout deliberately triggers at the event loop's next opportunity, producing a fast repeatable demonstration.

Real deadlines come from response requirements and service behavior, not from copying this zero value.

## Follow one execution

```python
import asyncio
async def work():
    try:
        await asyncio.Event().wait()
    finally:
        print("closed")

async def main():
    try:
        async with asyncio.timeout(0):
            await work()
    except TimeoutError:
        print("timeout")

asyncio.run(main())
```

```text
closed
timeout
```

The example uses a zero deadline so cancellation occurs as soon as the coroutine yields at await. When cancellation arrives, finally prints closed. On leaving the timeout block, the outer except receives TimeoutError and prints timeout.

## A timeout scope can finish successfully

Work completed before its deadline leaves normally. A short yielding operation with a generous deadline illustrates the success path rather than measuring real responsiveness.

```python
import asyncio

async def main():
    try:
        async with asyncio.timeout(60):
            await asyncio.sleep(0)
            result = "ready"
    except TimeoutError:
        print("timeout")
    else:
        print(result)

asyncio.run(main())
```

```text
ready
```

Normal execution prints `ready`. The timeout policy remains available but activates only on expiration. Keep successful completion, work failures, and deadline cancellation conceptually distinct.

## Cancellation needs an opportunity to arrive

Cooperative cancellation does not forcibly stop an arbitrary Python statement. A task normally receives `CancelledError` at a suitable suspension point. Long CPU work without yielding prevents timely event-loop deadline handling.

A timeout is therefore not an absolute wall-clock guarantee. Cleanup may also take time. It is a structured limit within cooperative execution.

## Clean up and let cancellation continue

`work` prints `closed` in `finally`; leaving the timeout scope then produces `TimeoutError`, and `main` prints `timeout`. If explicitly catching `CancelledError` for cleanup, normally re-raise afterward. Swallowing it can disrupt TaskGroup or timeout behavior.

In Python 3.12, `CancelledError` derives from `BaseException`, so ordinary `except Exception` does not catch it. Distinguish task-lifecycle control from work failures.

Catch the converted `TimeoutError` outside the context manager, where that conversion becomes visible. The final project combines streaming, batches, and task ownership so time limits can later be added at clear boundaries.
