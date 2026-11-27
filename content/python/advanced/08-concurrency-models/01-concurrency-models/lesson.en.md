---
schema_version: 1
title: "Threads, Processes, and asyncio"
description: "Compare concurrency models before studying `asyncio` in detail."
---

# Threads, Processes, and asyncio

A program has to read several files, send requests to another service, and compute on the results. If it finishes each job before starting the next, waiting for one request leaves all the other jobs idle. “Run everything in parallel” sounds like an answer, but it does not yet identify the right tool. Reading a file is mostly **waiting for I/O**; a long calculation is mostly **using the CPU**. Those delays call for different ways of organizing work.

## First distinguish concurrency from parallelism

**Concurrency** coordinates multiple jobs so they make progress over the same period. One cook can put water on the stove, wash vegetables while it heats, then return to the stove: the jobs advance by turns. **Parallelism** means jobs really run at the same instant on different processing units, like two cooks working together. Concurrency does not promise that several CPU cores are computing. Parallelism does not make the program correct by itself.

An **I/O-bound** job spends much of its time waiting for a file, database, or network operation. A **CPU-bound** job spends its time computing. Before adding workers, measure or at least observe where time is going. If the database is the bottleneck, more processes may simply give it more work. If every job lasts only a few microseconds, creating and coordinating workers may cost more than the work they do.

```text
I/O-bound:  [chạy] ── chờ ── [chạy] ── chờ ── [xong]
CPU-bound: [tính tính tính tính tính tính tính] ── [xong]
```

This is a timeline, not a drawing of threads or an event loop. A waiting interval gives another job a chance to advance; a computing interval needs processing capacity. When a job contains both, ask which part limits the whole program instead of attaching one label to the entire program.

## How do the three models store state and yield control?

A **thread** is a path of execution inside a **process**. Threads in one process see shared memory and can refer to the same Python object. Sharing data is convenient, but if two threads change mutable state, their operations may interleave and lose an update. A **race condition** is a bug whose result depends on an unpredictable execution order. A `Lock` protects a read–modify–write operation that must stay together; a lock covering too much work makes the threads wait for one another. `ThreadPoolExecutor` is a standard API for submitting functions to worker threads and often suits I/O with a blocking API.

Each **process** has its own memory space. One process cannot directly change a Python object in another process's memory the way two threads in one process can. `ProcessPoolExecutor` distributes computation across processes to use multiple CPU cores, but starting workers and transferring arguments and results have a cost. Data must be serializable under the rules of `multiprocessing`; an open file handle or connection is not as easy to send as an integer or string. Process-creating code should run from a script with a main guard, especially on systems that start a process by importing the module again. A successful REPL experiment is not enough evidence that process code is ready to run everywhere.

**`asyncio`** coordinates **coroutines** in an **event loop**. A coroutine yields control only when it reaches a suitable `await`; the event loop can then run another task while the first operation waits for I/O. Coroutines in the same event loop may share objects, so state can still change between two `await` points. A blocking call inside a coroutine holds the event loop. The next lesson examines `async def` and `await` more closely.

| Question | Thread | Process | `asyncio` |
| --- | --- | --- | --- |
| Memory between workers | Shared in one process | Separate per process | Usually shared in the event loop |
| Who switches execution? | The operating system schedules threads | The operating system schedules processes | A coroutine yields at `await` |
| A useful starting point | I/O through a blocking API | Computation that needs multiple cores | I/O through a real async API |
| Costs to consider | Coordinating shared state | Starting workers, serialization, data transfer | Async APIs and code that does not block |

In a regular CPython build, the **GIL** limits the speedup of threads running CPU-bound pure Python code. That does not make threads useless: while one thread waits for I/O, another can progress. CPython also has a separate free-threaded configuration, so state the version and build when discussing performance. A process for CPU-bound work is a hypothesis to measure, not a promise that every calculation will become faster.

## Trace a decision instead of memorizing tool names

Consider three jobs: calling an HTTP library that offers only blocking functions, compressing a large block of data with pure Python code, and calling a client with an async API. The first spends time waiting but offers no `await`, so a thread pool is a reasonable first experiment. The second may need several cores, making a process pool worth testing after accounting for data-transfer cost. The third exposes async wait points, so `asyncio` can coordinate many calls without assigning a thread to each one.

We can record a job's *characteristics* before choosing a model. This code creates no workers; it makes the distinction between waiting and computing explicit:

```python
def bottleneck(cpu_ms, wait_ms):
    if cpu_ms > wait_ms:
        return "compute"
    return "waiting"

print(bottleneck(80, 10))
print(bottleneck(5, 120))
```

```text
compute
waiting
```

These are hypothetical profiles, not performance measurements. Change `80, 10` to `20, 30` and the result becomes `waiting`; change them to `30, 20` and it becomes `compute`. Altering one factor changes the question you need to solve. The practice exercise asks you to choose a model from a workload and API type. Before writing its `if` branches, explain each input pair in words as we did here.

## Three mistakes when adding concurrency

**Mistake 1: treating a shared-state update as one indivisible step.** Here we simulate an interleaving in which two workers both read `count` before either writes it. No real threads run in this example, so the output is deterministic; it exposes the logic of a lost update.

```python
count = 0
first_seen = count
second_seen = count
count = first_seen + 1
count = second_seen + 1
print(count)
```

```text
1
```

We wanted two increments to produce `2`, but the second write replaces the value from the first. With actual threads, protect the entire read–modify–write operation with a `Lock`, or avoid the shared mutable counter by letting each worker return a value to combine in one place. In sequential code, the simple correction reads the updated value each time:

```python
count = 0
count = count + 1
count = count + 1
print(count)
```

```text
2
```

**Mistake 2: printing completion order and assuming it is input order.** The worker that finishes first need not be the one submitted first. `completed` simulates results arriving in the order C, A, B:

```python
completed = [(2, "C"), (0, "A"), (1, "B")]
print(" ".join(value for _, value in completed))
```

```text
C A B
```

If the output contract requires input order, keep each item's index when submitting the work and sort the results by index before printing:

```python
completed = [(2, "C"), (0, "A"), (1, "B")]
ordered = sorted(completed, key=lambda pair: pair[0])
print(" ".join(value for _, value in ordered))
```

```text
A B C
```

**Mistake 3: writing `async def` but calling a blocking operation.** The next example previews the next lesson. `time.sleep()` has no `await` point. The `slow` task keeps the event loop until it finishes, and only then does `quick` run. The short pause demonstrates output order; it is not a benchmark.

```python
import asyncio
import time

async def slow():
    print("slow start")
    time.sleep(0.01)
    print("slow end")

async def quick():
    print("quick")

async def main():
    first = asyncio.create_task(slow())
    second = asyncio.create_task(quick())
    await first
    await second

asyncio.run(main())
```

```text
slow start
slow end
quick
```

Using an asynchronous waiting operation allows `slow` to yield. In a real application, replace a blocking API with a genuinely async one or move the blocking work to an appropriate worker. Adding `async` to the function name alone is insufficient:

```python
import asyncio

async def slow():
    print("slow start")
    await asyncio.sleep(0)
    print("slow end")

async def quick():
    print("quick")

async def main():
    first = asyncio.create_task(slow())
    second = asyncio.create_task(quick())
    await first
    await second

asyncio.run(main())
```

```text
slow start
quick
slow end
```

## Where the selection rules stop

A blocking API may execute native code that releases the GIL; a tiny calculation may not be worth sending to a process. An async API can still contain a long CPU-bound section between two `await` points, and that section blocks the event loop. The more data a process receives, the more its copy and serialization costs matter. A thread lock fixes a particular race, but it cannot repair a design in which many parts of a program mutate shared state without a rule for ownership. No model automatically promises a timeout, output order, or cancellation behavior; you must specify those in the program's contract.

The practice on this website only classifies a model with a pure function. It does not create threads or processes inside the sandbox. When you try the real APIs in a separate environment, check access to resources, stopping conditions, and how results are collected before measuring performance. That matters especially for network and file work, where the external system can affect the result.

## Keep in mind

- Look at waiting time and computing time before choosing a concurrency model.
- Threads share memory within a process; shared mutable state needs update rules.
- Processes separate memory and can use multiple cores, but transferring data costs time.
- `asyncio` needs an async API and `await` points; blocking operations hold the event loop.
- Keep input indexes when output must preserve input order, regardless of finish times.

The next lesson moves from the three-model picture to one concrete coroutine. You will see what `async def` creates, what `await` does, and why calling a coroutine does not run it.
