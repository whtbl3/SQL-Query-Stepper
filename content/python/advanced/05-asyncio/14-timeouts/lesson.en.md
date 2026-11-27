---
schema_version: 1
title: "Timeouts and cancellation"
description: "Set deadlines and clean up when a task is cancelled."
---

# Timeouts and cancellation

An order processing program may need to wait for another service. If that service never answers, waiting forever leaves the user watching a spinner. You can set a time limit for the whole operation. But what does Python do to work that is still waiting when the deadline arrives, and will resource cleanup still run? The answers determine whether the program can continue safely.

In the previous lesson, `TaskGroup` gave several tasks a shared lifetime. This lesson adds a time boundary to that lifetime. We use `asyncio.Event().wait()` to create a wait that will not complete by itself; the output order can then be checked without depending on machine speed.

## What are timeout and cancellation?

A **timeout** is a limit on how long the caller agrees to wait for an operation. **Cancellation** is a request that a task stop at a point where it can yield control. In `asyncio`, that request appears inside the coroutine as `CancelledError`. It does not forcibly stop CPU instructions at once. The coroutine must reach an `await` point to receive the request.

Imagine a clerk waiting for a confirmation. When the clock runs out, the clerk puts away the open documents, then tells the customer that the wait has ended. Cleanup belongs to the active work; reporting the deadline belongs to the caller. These actions occur in order:

```text
caller đặt deadline
    → coroutine đang await nhận cancellation
    → khối finally dọn dẹp
    → caller nhận TimeoutError ngoài timeout context
```

`TimeoutError` and `CancelledError` therefore describe different positions in the flow. Inside the coroutine, cancellation signals a stop; outside `asyncio.timeout(...)`, the caller normally sees `TimeoutError`. If the caller explicitly invokes `task.cancel()` without a timeout context, awaiting that task can instead raise `CancelledError`.

## Syntax and where to catch the error

`async with asyncio.timeout(seconds):` creates a context with a deadline. Put the relevant `await` calls inside its body. Place `except TimeoutError` **outside** the `async with` block: the context manager converts cancellation to `TimeoutError` as it exits. `seconds` is a relative number of seconds from entering the context. A value of `0` is useful for checking the immediate timeout path.

For a single await, `await asyncio.wait_for(operation, timeout=seconds)` is another option. `wait_for` returns the operation's value if it finishes in time; otherwise it requests cancellation and raises `TimeoutError`. `asyncio.timeout` is convenient when several steps share one deadline, while `wait_for` wraps one particular await.

## Trace an expired operation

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

`asyncio.run(main())` creates an event loop and runs `main`. `main` enters a timeout context with a zero deadline, then calls `work`. The latter reaches `Event().wait()`. Because the event is never set, the coroutine yields at `await`. The deadline has arrived, so cancellation is delivered at that point. The stack starts leaving `work`, but its `finally` block runs first and prints `closed`. Back in the timeout context, the expired wait becomes `TimeoutError`. The `except` outside catches it and prints `timeout`.

Without `finally`, the caller would still observe a timeout, but `closed` would not appear. A timeout does not know which resources your coroutine must release. If `work` holds a file or lock, `work` must release it in `finally` or in a suitable context manager.

## Variation: finish before the deadline

Replace the indefinite wait with one short yield. The operation finishes, the timeout context exits normally, and the `except` branch is skipped:

```python
import asyncio

async def main():
    try:
        async with asyncio.timeout(1):
            await asyncio.sleep(0)
            print("ready")
    except TimeoutError:
        print("too late")

asyncio.run(main())
```

```text
ready
```

`asyncio.sleep(0)` yields control and then becomes ready; it is not pretend external I/O. A tiny positive deadline can still depend on scheduling when you run an experiment. The one second here simply keeps the example readable. In a real program, choose the deadline according to the operation's requirements rather than using one value everywhere.

## Variation: limit one await

When only one operation needs a limit, `wait_for` offers compact syntax. The `result` parameter of `asyncio.sleep` supplies a predictable return value:

```python
import asyncio

async def main():
    value = await asyncio.wait_for(
        asyncio.sleep(0, result="ready"), timeout=1
    )
    print(value)

asyncio.run(main())
```

```text
ready
```

Here `wait_for` returns `ready`; it does not require you to read a separate task result. If you replace the operation with `Event().wait()` and the timeout with `0`, the operation is asked to cancel and the caller gets `TimeoutError`. When several steps share **one** time budget, enclosing them in one `asyncio.timeout` states the intention more clearly than giving each step its own timeout.

## Three common mistakes

**Catching on the wrong side of the context.** The context produces `TimeoutError` only as it exits. An `except` inside the context cannot catch that context's deadline:

```python
import asyncio

async def main():
    async with asyncio.timeout(0):
        try:
            await asyncio.Event().wait()
        except TimeoutError:
            print("caught inside")

asyncio.run(main())
```

```text
TimeoutError
```

The final traceback line is `TimeoutError`, while `caught inside` is never printed. Move `try/except TimeoutError` outside the entire `async with`, as in the main example. For cleanup inside the coroutine, use `finally` instead of relying on an inner `except TimeoutError`.

**Swallowing cancellation.** Catching `CancelledError` without raising it again makes the timeout context think its body completed normally:

```python
import asyncio

async def work():
    try:
        await asyncio.Event().wait()
    except asyncio.CancelledError:
        print("ignored cancellation")

async def main():
    async with asyncio.timeout(0):
        await work()
    print("finished")

asyncio.run(main())
```

```text
ignored cancellation
finished
```

The caller loses the expected `TimeoutError`. Put cleanup in `finally`, or, if you must catch `CancelledError` to log it, `raise` again afterward. Avoid an overly broad `except BaseException` that might accidentally swallow cancellation.

**Forgetting to handle timeout at the caller.** An unhandled timeout ends the program with a traceback:

```python
import asyncio

async def main():
    await asyncio.wait_for(asyncio.Event().wait(), timeout=0)

asyncio.run(main())
```

```text
TimeoutError
```

If expiry is expected, the caller should use `try/except TimeoutError` and choose a message, fallback value, or stop. Do not fix this by catching every `Exception` and ignoring it; that hides programming errors too.

## Edge cases and limits

A zero timeout usually expires at the first wait point; it is useful for checking cancellation. An empty input or an operation that returns immediately without yielding can finish before cancellation is delivered. A timeout therefore does not guarantee that CPU work will be interrupted at the exact second. Synchronous `time.sleep` also holds the event loop and delays deadline handling. Use async APIs for waiting. For CPU heavy work, consider the process boundary discussed in the concurrency section.

`finally` ensures cleanup **starts** as the stack unwinds, but cleanup itself must be bounded. If cleanup waits forever, the caller remains stuck. One deadline for an entire request differs from a deadline for each step: three steps with up to one second each can take more than one second in total. Choose the boundary according to what the caller actually needs to wait for.

A timeout also does not prove that an external operation failed to happen. If you send a write command and time out while waiting for the response, the receiver may already have committed it. Blind retries can write twice. Real applications need an idempotency rule or a status check before retrying. This lesson only simulates internal waits and has no such side effect.

## Summary

- `asyncio.timeout(seconds)` gives a block of awaits a deadline; catch `TimeoutError` outside the block.
- Cancellation enters a coroutine at a yield point such as `await`; it does not instantly stop CPU code.
- Release resources in `finally` and do not swallow `CancelledError`.
- `asyncio.wait_for` suits one await; a timeout context suits several steps with one deadline.
- The caller chooses what to do on expiry; a timeout does not itself specify retries or recovery.

The next lesson uses deadlines and `TaskGroup` in a batched pipeline. You will define output order, limit running tasks, and decide what happens when a batch fails.
