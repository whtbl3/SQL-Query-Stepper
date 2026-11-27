---
schema_version: 1
title: "Groups of Tasks with asyncio.TaskGroup"
description: "Start tasks in a group and read their results after the group finishes."
---

# Groups of Tasks with asyncio.TaskGroup

The previous lesson ran one coroutine and waited for its result. Now imagine two independent I/O operations that each fetch a label. If you await the first until it finishes and only then create the second, their waiting periods occur one after the other. To let both progress over the same period, schedule both before waiting for their results. But free-floating tasks raise another question: who ensures they finish or report an error before the main function leaves?

## A task is a scheduled coroutine

Calling `work(...)` creates a **coroutine object**. `asyncio.create_task(work(...))` creates a **Task** and schedules that coroutine on the event loop. The Task retains its state and, once finished, its result or exception. An **`asyncio.TaskGroup`** gives related tasks one lifetime. When its `async with` block exits normally, the tasks in the group are finished. If one task fails with an exception other than `CancelledError`, the group cancels its remaining tasks and reports the failure outside as an `ExceptionGroup`.

```text
vào async with TaskGroup
  ├─ create_task(job A) ── chạy ── chờ ── xong
  └─ create_task(job B) ── chạy ── chờ ── xong
ra khỏi async with: mọi task trong nhóm đã hoàn tất hoặc nhóm đã báo lỗi
```

This is **structured concurrency**: the child jobs live inside a visible block of code. A reader can locate the boundary that waits for the whole group. “Progress together” does not mean the tasks execute Python simultaneously on two CPU cores. They yield at `await` points, as in the previous lesson.

## Read the syntax and the result boundary

The general form is `async with asyncio.TaskGroup() as group:`. Inside it, `group.create_task(coroutine)` returns a Task; keep a reference if you need its result. When the block body ends, TaskGroup waits for its tasks. Only after the block exits normally is `task.result()` guaranteed to have a value. Calling `.result()` too early raises `InvalidStateError` because the task is unfinished. If the group fails, handle its exception before assuming its tasks have usable results.

`async with` differs from ordinary `with` because entering or leaving the block may involve async work. You do not have to write your own loop to await every task. TaskGroup does not, however, choose output order. If each task prints as soon as it finishes, output may follow completion order. If the contract requires input order, keep Tasks in creation order and print their results after the group finishes.

## Two tasks and an explicit output order

This example uses very short `asyncio.sleep` calls to simulate I/O. The `blue` task may finish before `red`, but values are printed only after the group, in the `left`, `right` order specified by the code:

```python
import asyncio

async def work(tag, delay):
    await asyncio.sleep(delay)
    return tag.upper()

async def main():
    async with asyncio.TaskGroup() as group:
        left = group.create_task(work("red", 0.01))
        right = group.create_task(work("blue", 0))
    print(left.result(), right.result())

asyncio.run(main())
```

```text
RED BLUE
```

Trace the steps. `main` enters the group and creates Task `left`, then Task `right`; both `create_task` calls immediately return Task objects. At the end of the `async with` body, the group waits for both. `work("red", ...)` and `work("blue", ...)` yield at their `await asyncio.sleep(...)` points. `blue` can finish first, but neither worker prints. Once the group exits, each `.result()` returns a string; `print` reads `left` first and therefore outputs `RED BLUE`. If you change the two `tag` arguments without changing the print expression, the order still follows those references.

| Moment | `left` | `right` | Safe to read result? |
| --- | --- | --- | --- |
| Immediately after two `create_task` calls | may not have started | may not have started | No |
| While leaving the group block | running or waiting | running or waiting | The group is waiting |
| After the block exits normally | finished | finished | Yes |

The table is not a fixed schedule for the two Tasks. It states only the boundary at which reading results is safe. The example does not depend on exactly which Task the event loop runs first.

## Two variations to consider

An empty group is valid. With no Tasks to await, code after the block runs normally:

```python
import asyncio

async def main():
    async with asyncio.TaskGroup() as group:
        pass
    print("empty group finished")

asyncio.run(main())
```

```text
empty group finished
```

In a real program, the input list can be empty. If the program creates Tasks from that collection, it may produce an empty result collection; do not invent an output line unless the brief asks for one. The second variation keeps a Task under a key so its result remains associated with the input. Python dictionaries preserve insertion order, so this printed representation is deterministic:

```python
import asyncio

async def normalize(code):
    await asyncio.sleep(0)
    return code.lower()

async def main():
    async with asyncio.TaskGroup() as group:
        tasks = {code: group.create_task(normalize(code)) for code in ["B", "A"]}
    print({code: task.result() for code, task in tasks.items()})

asyncio.run(main())
```

```text
{'B': 'b', 'A': 'a'}
```

Each key is an input code and each value is a Task. The event loop may alternate the tasks, but the comprehension inserts entries for `"B"` and then `"A"`. After the group finishes, the result dictionary is built in that entry order. Duplicate input keys would collapse in a dictionary; use a list of indexed Tasks when every occurrence must remain. The exercise asks you to choose a structure that preserves order for an arbitrary number of codes.

## Three mistakes to recognize before adding tasks

**Mistake 1: reading `.result()` right after creating the Task.** No `await` point has yet given the Task a chance to run. We catch the error here to make the state visible instead of stopping the program:

```python
import asyncio

async def work():
    await asyncio.sleep(0)
    return "ready"

async def main():
    async with asyncio.TaskGroup() as group:
        task = group.create_task(work())
        try:
            print(task.result())
        except asyncio.InvalidStateError:
            print("not finished")

asyncio.run(main())
```

```text
not finished
```

Move the result read after the group's waiting boundary:

```python
import asyncio

async def work():
    await asyncio.sleep(0)
    return "ready"

async def main():
    async with asyncio.TaskGroup() as group:
        task = group.create_task(work())
    print(task.result())

asyncio.run(main())
```

```text
ready
```

**Mistake 2: awaiting each Task immediately after creating it.** This returns the right values but prevents their waits from overlapping. The two `start` lines are separated because task A finishes before task B is even created:

```python
import asyncio

async def step(name):
    print("start", name)
    await asyncio.sleep(0)
    print("end", name)

async def main():
    async with asyncio.TaskGroup() as group:
        await group.create_task(step("A"))
        await group.create_task(step("B"))

asyncio.run(main())
```

```text
start A
end A
start B
end B
```

Create both Tasks first, then let TaskGroup wait for them as the block exits:

```python
import asyncio

async def step(name):
    print("start", name)
    await asyncio.sleep(0)
    print("end", name)

async def main():
    async with asyncio.TaskGroup() as group:
        group.create_task(step("A"))
        group.create_task(step("B"))

asyncio.run(main())
```

```text
start A
start B
end A
end B
```

**Mistake 3: assuming that other tasks and code after the group proceed normally when one child fails.** A child raises `ValueError`; TaskGroup groups the failure and sends it outside the block. `print("finished")` is never reached:

```python
import asyncio

async def fail():
    raise ValueError("bad record")

async def main():
    async with asyncio.TaskGroup() as group:
        group.create_task(fail())
    print("finished")

asyncio.run(main())
```

```text
ExceptionGroup: unhandled errors in a TaskGroup (1 sub-exception)
```

To continue after this failure, handle the `ExceptionGroup` outside the block. `except*` selects child exceptions of one type; the following example prints only the type name to keep output stable:

```python
import asyncio

async def fail():
    raise ValueError("bad record")

async def main():
    try:
        async with asyncio.TaskGroup() as group:
            group.create_task(fail())
    except* ValueError as errors:
        print(type(errors.exceptions[0]).__name__)

asyncio.run(main())
```

```text
ValueError
```

## TaskGroup's boundaries

When one child fails, unfinished siblings are cancelled. They should allow cancellation to propagate and use `finally` to clean up resources; swallowing `CancelledError` carelessly can keep the group from finishing. A Task that happened to finish before a sibling failed may have a result, but do not make program logic depend on which Task “got there first.” A stable contract says what to do when the whole group succeeds and what to do when the whole operation fails.

TaskGroup does not cap the number of Tasks that exist at once. Creating tasks for millions of inputs in one group can exhaust memory or overwhelm a service. Split inputs into batches or use an appropriate concurrency limit; the final project does this. TaskGroup also does not set a timeout. The next lesson adds a deadline. Finally, tasks on one event loop do not make CPU-bound Python code use multiple cores. Return to the thread/process/asyncio comparison when computation is the bottleneck.

## Keep in mind

- `create_task` schedules a coroutine and returns a Task object, not its immediate result.
- TaskGroup ties a Task's lifetime to a visible `async with` block.
- After a group exits normally, its Tasks are finished and their results can be read.
- Create Tasks before waiting if their I/O waits should overlap.
- A failing Task may cancel siblings and report an `ExceptionGroup`; a group does not limit Task count.

The next lesson sets a deadline and traces what happens when an operation is cancelled. Cleanup in `finally` matters when a Task would otherwise wait indefinitely.
