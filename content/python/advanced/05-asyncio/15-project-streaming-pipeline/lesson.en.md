---
schema_version: 1
title: "Batched record processing project"
description: "Read records, limit running tasks, and preserve result order."
---

# Batched record processing project

Suppose you receive many product codes and must normalize each one before writing a report. Processing them one at a time is easy to follow, but each normalization might wait for I/O. Creating a task for **every** code at once makes the task count grow with the input. A middle approach takes small groups, handles codes within a group concurrently, and only then moves to the next group.

This project joins ideas you have learned: a **generator** produces groups on demand, `TaskGroup` manages the tasks in one group, and a timeout can limit how long the group waits. The goal is not to fit in as much syntax as possible. Keep three rules clear: the maximum number of tasks per group, the order of printed results, and the point at which an error stops processing.

## The pipeline model

A **pipeline** is a chain of steps that takes data from a source to output. Here each record is a string. A **batch** is a group of records processed in one pass. We keep a list of tasks in the original record order. After `TaskGroup` exits, we read `task.result()` in that list order. The order in which tasks finish does not determine print order.

```text
input records → generator chia batch → TaskGroup xử lý batch
              → đọc result theo vị trí → in dòng output
```

This pipeline still holds one batch in memory. Processing in batches means the number of concurrent tasks is bounded by batch size; it does not mean the program uses no memory. If the input is a large list, the source list still exists. To read a real file line by line, you would replace the source with the file's iterator.

## Syntax at each boundary

`range(0, len(values), size)` yields start positions separated by `size`. The slice `values[start:start + size]` gives a batch, even when the last one is shorter. `yield` turns the function into a generator: the `for` loop requests the next batch only when needed. Within `async with asyncio.TaskGroup() as group`, each `group.create_task(transform(code))` creates a task owned by the group. On leaving the block, every task in that batch has finished or the group has reported an error. Only then do we read results.

Do not call `task.result()` immediately after `create_task`: the task may not have run yet. Nor should you collect the tasks of every batch in one huge list if the goal is bounded concurrency. `size` must be a positive integer. If it is zero, `range` raises `ValueError`, so real code should validate it early.

## Run a batch and trace every step

```python
import asyncio

def batches(values, size):
    for start in range(0, len(values), size):
        yield values[start:start + size]

async def transform(code):
    await asyncio.sleep(0)
    return code.lower()

async def main():
    for batch in batches(["A", "B", "C"], 2):
        async with asyncio.TaskGroup() as group:
            tasks = [group.create_task(transform(code)) for code in batch]
        print(" ".join(task.result() for task in tasks))

asyncio.run(main())
```

```text
a b
c
```

`main` requests batches from `["A", "B", "C"]` with `size=2`. First, `start=0` and the slice produces `["A", "B"]`. Two tasks are created in A, B order. `asyncio.sleep(0)` only simulates a yield point. Once `TaskGroup` exits, both tasks have returned lowercase strings. The `tasks` list is still ordered A, B, so the first line is `a b`. Next, `start=2` and the slice contains only `["C"]`, producing one task and the line `c`. There is no `start=4`, since `range(0, 3, 2)` has stopped.

Following `"C"` separately checks the last batch: it is not dropped just because there is no second record. If B finishes before A, the first line is still `a b`, because the task list preserves input order. If you need to print as soon as each task finishes, that is a different output contract; you must attach positions if you want to recover input order later.

## Variation: a full last batch and empty input

Change the three records to four. The generator yields two full batches of two elements:

```python
def batches(values, size):
    for start in range(0, len(values), size):
        yield values[start:start + size]

for batch in batches(["A", "B", "C", "D"], 2):
    print(batch)
```

```text
['A', 'B']
['C', 'D']
```

With empty input, `range(0, 0, size)` yields no position. There is no batch, task, or output line:

```python
def batches(values, size):
    for start in range(0, len(values), size):
        yield values[start:start + size]

print(list(batches([], 2)))
```

```text
[]
```

The empty case is not an error; it follows naturally from the generator. If the program should print `"no records"`, the caller must choose that behavior explicitly.

## Variation: retain order despite different finish times

One task can finish before an earlier task. Let B wait less than A to see the difference between completion order and result reading order:

```python
import asyncio

async def transform(code, delay):
    await asyncio.sleep(delay)
    print("done", code)
    return code.lower()

async def main():
    async with asyncio.TaskGroup() as group:
        tasks = [group.create_task(transform("A", 0.01)),
                 group.create_task(transform("B", 0))]
    print("results", *(task.result() for task in tasks))

asyncio.run(main())
```

```text
done B
done A
results a b
```

The two `done` lines show when tasks finish. The `results` line reads the `tasks` list. A real program should not rely on completion order to produce fixed output. The delays here only make the distinction visible. The guarantee is that `results a b` appears after the group finishes and follows the task list order.

## Three common mistakes

**A batch size of zero.** `range` needs a nonzero step:

```python
print(list(range(0, 3, 0)))
```

```text
ValueError: range() arg 3 must not be zero
```

Check `size > 0` at the start of the function and raise a clear error. A negative value is also unsuitable for this walk from index `0` toward `len(values)`: the generator yields no batches even with data present.

**Reading a result before waiting for the group.** A newly created task might be unfinished. A minimal example shows that `result()` can fail immediately:

```python
import asyncio

async def job():
    await asyncio.sleep(0)
    return "done"

async def main():
    task = asyncio.create_task(job())
    print(task.result())

asyncio.run(main())
```

```text
asyncio.exceptions.InvalidStateError: Result is not set.
```

Read results after exiting `TaskGroup`, or `await task` if you manage a task separately. `create_task` only schedules work; it does not compute a result synchronously.

**Confusing `append` and `extend` when collecting output.** `append(batch)` keeps the whole batch as one element. If you need a flat list, use `extend(batch)`:

```python
output = []
output.append(["a", "b"])
print(output)
```

```text
[['a', 'b']]
```

The code runs, but the output shape is wrong if the caller expects `["a", "b"]`. Changing the call to `output.extend(["a", "b"])` adds each string separately. This is a data shape error, so a traceback will not find it; compare the result with the output contract.

## Edge cases, errors, and cleanup

Empty input yields no batch. The last batch can be shorter than `size`. With `size=1`, every batch has one record, so records are no longer concurrent. A `size` larger than the record count makes just one batch. For a very large source, `batches(values, size)` still requires a sequence supporting `len` and slicing; it does not stream directly from a file. `itertools.batched` is an option in Python 3.12 for an iterable source, but you still must decide the task and output rules.

If one task in a `TaskGroup` fails, the group cancels the others and reports an error on exit. Previous batches might already have printed; later batches have not started. Whether to stop entirely, record per-record errors, or continue depends on the application. Do not catch every error and silently drop a batch: output readers will assume those records were processed. If the source is a file, manage its lifetime with `with` so it closes on an exception or cancellation. If you add a timeout to each batch, remember that the deadline limits **waiting for that batch**; it does not prove that external side effects have been undone.

## Summary

- A generator gives the caller each batch on request; the last batch can be shorter.
- `TaskGroup` waits for a batch's tasks before you read their `result()` values.
- A task list in input order keeps output stable even if scheduling differs.
- Validate `size > 0` and define behavior for empty input, task failures, and timeouts.
- Batch size bounds the task count, while a large source list still occupies its own memory.

You have combined a data source, generator, tasks, and cleanup into a flow that can be explained step by step. When extending this project, write down the output and error contract first, then increase concurrency.
