---
schema_version: 1
title: "Coroutines with async and await"
description: "Run a coroutine and use the result after awaiting it."
---

# Coroutines with async and await

In the previous lesson, you saw that `asyncio` is useful when a program has many I/O operations with async APIs. Now narrow the picture. Suppose a function must wait for an operation before building a label to print. If you call it like an ordinary function and immediately use its result, you may receive a **coroutine object** instead of a string. The program has not yet done the work you thought it did.

## What does an async function create?

A **coroutine function** is declared with `async def`. Calling it creates a **coroutine object**: work that can be run later. The call alone does not execute the function body in the way a normal function call does. Another coroutine uses **`await`** to run it and receive its result. At the outer boundary of a script, `asyncio.run()` creates and manages an **event loop**, runs the main coroutine, and closes the loop afterward.

```text
async def prepare(...)  →  coroutine function
prepare("Maya")         →  coroutine object
await prepare("Maya")   →  result sau khi coroutine chạy xong
asyncio.run(main())     →  chạy main từ script thường
```

Separate three moments: defining the function, creating the coroutine object, and actually running it. This difference explains otherwise puzzling bugs. A `print` inside `async def` does not appear just because you called the function, and code expecting a string may receive a coroutine object. `await` is not a “make this fast” switch. It is a point at which the current coroutine may temporarily yield to the event loop while waiting for another awaitable.

## Read the syntax from outside inward

The smallest pattern is `async def name(...):`, with `await operation()` inside it, and `asyncio.run(name(...))` in ordinary script code. `async def` changes the kind of function created. `await` belongs inside `async def` and applies only to an **awaitable**: a coroutine, task, or object implementing the await protocol. `asyncio.run` crosses from synchronous script code into the event loop. In an ordinary script you usually call it once for the main coroutine. A notebook or framework may already own a loop and require a different entry point; do not nest `asyncio.run()` inside a coroutine that is already running.

`await` evaluates to the value returned by the other coroutine. If that coroutine has no explicit `return`, the value is `None`, just as with a normal function. Although a coroutine can yield, one `await` still waits for its result before the next line runs. To coordinate several jobs that make progress over the same period, you must create tasks or a task group. That is the next lesson.

## A complete program traced step by step

`asyncio.sleep(0)` is a very short simulated wait. It lets a coroutine yield without depending on a network service. This program has only one job, so yielding does not make it faster; the point is to observe control flow.

```python
import asyncio

async def prepare(name):
    await asyncio.sleep(0)
    return f"ready {name}"

async def main():
    label = await prepare("Maya")
    print(label)

asyncio.run(main())
```

```text
ready Maya
```

Python reaches the final line: `main()` creates a coroutine object for `main`, and `asyncio.run` puts it on the event loop. At `prepare("Maya")`, another coroutine object is created; `await` makes `main` wait for it. `prepare` reaches `await asyncio.sleep(0)` and yields. When it resumes, it returns the string `"ready Maya"`. The `await` in `main` receives that string and assigns it to `label`, and `print` outputs it. No line prints a coroutine object because the code waits for the value before using it.

| Step | Running location | `label` in `main` |
| --- | --- | --- |
| `main()` is given to the loop | `main` begins | not assigned |
| `await prepare("Maya")` | `prepare` runs and yields at `sleep` | still not assigned |
| `prepare` returns the string | control returns to `main` | `"ready Maya"` |
| `print(label)` | `main` | prints `ready Maya` |

`return` does not print anything. It hands a value to the place awaiting it. This matters in the practice exercise: a program has output only if `print` is called in the right place.

## Change one factor at a time

If you do not need a `main` wrapper, ordinary code can receive the main coroutine's result from `asyncio.run`:

```python
import asyncio

async def prepare(name):
    await asyncio.sleep(0)
    return f"ready {name}"

print(asyncio.run(prepare("Leo")))
```

```text
ready Leo
```

Here `asyncio.run` returns the string from `prepare`, and `print` outputs it. It does not turn every function in the program into an async function; only the coroutine passed into the loop follows this path. Change the name to `"Ava"` and the output becomes `ready Ava`, while the order of operations stays the same.

Another variation uses two consecutive `await` expressions. Read the output before assuming there is concurrency:

```python
import asyncio

async def step(name):
    print("start", name)
    await asyncio.sleep(0)
    print("end", name)

async def main():
    await step("A")
    await step("B")

asyncio.run(main())
```

```text
start A
end A
start B
end B
```

`main` does not reach `step("B")` until `step("A")` finishes. `sleep(0)` yields to the event loop, but no B task has been scheduled yet. Consecutive awaits still run these two jobs in order. Replacing `"A"` and `"B"` with other names changes the printed words, not their order. In the next lesson, we will create multiple tasks before waiting for them, and completion order will need separate attention.

## Three common mistakes at the async boundary

**Mistake 1: calling a coroutine function and treating the object as its result.** This code does not raise an exception, but the output shows that `prepare()` has not returned the string. The final `close()` avoids leaving an unawaited coroutine behind in this intentionally wrong example.

```python
async def prepare():
    return "ready"

job = prepare()
print(type(job).__name__)
job.close()
```

```text
coroutine
```

To obtain a result in outer synchronous code, run the coroutine on an event loop:

```python
import asyncio

async def prepare():
    return "ready"

print(asyncio.run(prepare()))
```

```text
ready
```

**Mistake 2: awaiting a value that is not awaitable.** `await` cannot be applied to every expression. Integer `3` is already a value, not work to wait for:

```python
import asyncio

async def main():
    value = 3
    print(await value)

asyncio.run(main())
```

```text
TypeError: object int can't be used in 'await' expression
```

Keep the value and use it directly; await only an actual async operation:

```python
import asyncio

async def main():
    value = 3
    await asyncio.sleep(0)
    print(value)

asyncio.run(main())
```

```text
3
```

**Mistake 3: writing `await` at the top of a script.** In a normal CPython script, the parser does not permit `await` outside `async def`:

```python
import asyncio
await asyncio.sleep(0)
```

```text
SyntaxError: 'await' outside function
```

Move the waiting operation into the main coroutine and call it from the script:

```python
import asyncio

async def main():
    await asyncio.sleep(0)
    print("done")

asyncio.run(main())
```

```text
done
```

## Edge cases and questions still open

`asyncio.sleep(0)` performs no real I/O, so it does not prove that the program handles network requests faster. A coroutine can return `None`; it can also raise an exception that reaches the awaiting location. If it calls `time.sleep()` or another long blocking function, the event loop cannot run another task until that call finishes. A long Python calculation between two `await` points also makes other tasks wait. `asyncio` helps when the library exposes genuinely async operations and most time is spent waiting for I/O.

Do not create a coroutine object and forget it. Besides leaving the work undone, CPython may warn that the coroutine was never awaited when the object is collected. Do not call `asyncio.run()` from a loop that is already running either. Inside a coroutine, use `await`; a framework that owns a loop specifies its own entry point. When reading code, underline its `await` points: another job can progress there, and shared state may change before your code resumes.

## Keep in mind

- Calling a coroutine function creates a coroutine object; it does not run the body to obtain a result.
- `await` waits for an awaitable and gives its result to the surrounding expression.
- `asyncio.run()` takes the main coroutine from a script into the event loop.
- Consecutive awaits do not create concurrency by themselves; schedule multiple tasks for progress over the same period.
- Only genuinely async operations yield; blocking code in a coroutine still blocks the loop.

The next lesson uses `TaskGroup` to create several tasks before waiting for the group. You will see when tasks are scheduled, when their results can be read, and what happens if one task fails.
