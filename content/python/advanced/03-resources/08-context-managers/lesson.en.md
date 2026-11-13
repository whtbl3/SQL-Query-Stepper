---
schema_version: 1
title: "Writing a Context Manager with contextlib"
description: "Run cleanup when leaving a with block, including on error."
---

# Writing a Context Manager with contextlib

## Opening a resource is only half the job

Opening a file, acquiring a lock, or starting a session usually requires a matching release. Cleanup placed only at the end of straight-line code can be skipped by an earlier exception.

A **context manager** defines entering and leaving a resource-use scope. Callers focus on work inside `with`, while the manager handles setup and cleanup.

```text
Enter with
     ↓
Prepare resource
     ↓
Execute body ── success or exception
     ↓
Clean up on leaving scope
     ↓
Continue or propagate exception
```

`contextlib.contextmanager` builds one from a generator. Code before `yield` prepares, `yield` hands control to the body, and subsequent code handles exit. This generator must yield exactly once.

The sample session only prints `open` and `close`; it is not a real connection. Its purpose is to expose cleanup when the body raises `ValueError`.

## Follow one execution

```python
from contextlib import contextmanager
@contextmanager
def session():
    print("open")
    try:
        yield
    finally:
        print("close")

try:
    with session():
        raise ValueError("bad record")
except ValueError:
    print("handled")
```

```text
open
close
handled
```

The example prints open and hands execution to the with body at yield. The body raises, finally prints close, and the outer except prints handled. Cleanup completes before the caller handles the error.

## The context manager supplies the as value

A generator-based context manager supplies the body's resource through `yield`. A simple resource name keeps this example focused on control flow.

```python
from contextlib import contextmanager

@contextmanager
def resource():
    print("enter")
    try:
        yield "sample"
    finally:
        print("exit")

with resource() as name:
    print("using", name)
```

```text
enter
using sample
exit
```

`using sample` occurs between entry and exit. `name` receives the yielded value, not the manager function. Real managers commonly yield a resource object valid during the body.

## Why surround yield with try/finally?

An exception from the `with` body is thrown back into the generator at `yield`. Plain cleanup code afterward could be skipped. `finally` arranges cleanup during ordinary exception-based exits.

The output is therefore `open`, `close`, then `handled`. Catching an exception inside the manager without propagating it can make callers believe the operation succeeded; suppress failures only deliberately.

## The underlying protocol

A class can implement `__enter__` and `__exit__`. The entry result becomes the name after `as`; a generator manager supplies it using `yield value`. `__exit__` can suppress exceptions, so its contract matters.

Cleanup is not rollback. Closing a file does not erase already written bytes. Recovery from partial effects requires its own design. Nor does `finally` survive every forced process termination or power loss; its guarantee concerns normal control flow and exception unwinding.

Next we examine the data crossing resource boundaries: Python text versus file or network bytes.
