---
schema_version: 1
title: "Writing a Context Manager with contextlib"
description: "Run cleanup when leaving a with block, including on error."
---

# Writing a Context Manager with contextlib

## If you acquire something, decide when to release it

Files, connections, and some other resources have a lifetime: acquire them, work with them, then release them even if the code fails halfway through. `with` expresses that boundary in the program structure. A context manager prepares a resource on entry and cleans up on exit.

A class can define `__enter__` and `__exit__` directly. For a short setup-and-cleanup sequence, `contextlib.contextmanager` expresses the same idea with a generator. Code before `yield` runs on entry; code after it runs on exit.

## Trace the three moments of `with`

A `with` block has an entrance, a body, and an exit. For a class-based context manager, Python calls `__enter__` before the body and `__exit__` as the block ends. `__enter__` may return the object bound after `as`. With `@contextmanager`, code before `yield` is the entrance, the yielded value is bound after `as`, and code after `yield` is the exit. Both forms express an ownership boundary around a resource.

If the body raises an exception, Python still returns control to the context manager for cleanup. In a generator with `try/finally`, `finally` runs and the exception continues outward. Cleanup does not mean the work error has been repaired. A class-based `__exit__` receives exception information and may return a truthy value to suppress it; do so only when suppression is an explicit part of the contract.

## `finally` keeps the cleanup promise

```python
from contextlib import contextmanager

@contextmanager
def session():
    print("open")
    try:
        yield
    finally:
        print("close")

with session():
    print("work")
```

```text
open
work
close
```

`yield` hands control to the body of `with`. When the block ends, the `finally` code runs. If the body raises an exception, `finally` still runs before that exception continues outward. This is why cleanup should not simply follow a call that might fail without a `finally` guard.

## A context manager does not silently swallow errors

Here, `session` does not catch and discard exceptions. It only ensures `close` is printed before an error continues. A context manager may choose to handle an error, but that decision should be explicit; silently swallowing errors can make a caller believe the work succeeded.

`with open(...)` uses this mechanism to close a file. When writing a context manager, ask where the resource is acquired, what must run on exit, and who should handle errors. Those questions matter more than memorizing a decorator or special-method name.

## Make ownership visible

A file opened by `with open(...)` is closed when the block ends. Returning the file object and trying to read it later uses it after its lifetime. Likewise, a lazy generator may be created inside the block but begin reading after the file closes. A function that produces data from a resource should either return fully read data or expose an iterator whose caller keeps the resource open. Both designs can work when ownership is clear.

With several resources, cleanup order matters. Nested context managers exit in the reverse order of entry. If a connection opens before a transaction, the transaction should finish before the connection closes. The structure of `with` makes that order visible.

## Cleanup is broader than closing files

A context manager may restore temporary state, release a lock, finish a transaction, or measure elapsed time. The common idea is that actions surround a body even when it fails. A function decorated with `@contextmanager` must yield exactly once on its normal path; otherwise `with` has no proper handoff point.

Check: if the body raises, `"close"` still appears before the exception reaches the caller. `finally` guarantees cleanup during the exit path; it does not handle the work error on the caller's behalf.
## Variation: an error in the body still triggers cleanup

Wrap the caller in `try/except` to observe order without ending the example in a traceback:

```python
from contextlib import contextmanager

@contextmanager
def session():
    print("open")
    try:
        yield "resource"
    finally:
        print("close")

try:
    with session() as resource:
        print(resource)
        raise ValueError("failed")
except ValueError as error:
    print(error)
```

```text
open
resource
close
failed
```

The value after `yield` becomes `resource` inside `with`. The exception moves execution out of the body, `finally` prints `close`, and only then does the caller catch `ValueError` and print `failed`. Cleanup and error handling are separate responsibilities.

## Three mistakes in a custom context manager

**Never reaching `yield`.** `@contextmanager` needs a point where control is given to the `with` body:

```python
from contextlib import contextmanager

@contextmanager
def session():
    print("open")
    if True:
        return
    yield

with session():
    print("work")
```

```text
open
RuntimeError: generator didn't yield
```

Ensure the successful entry path reaches exactly one `yield`. If preparation fails, raise a meaningful exception rather than returning silently; the body cannot run without its resource.

**Yielding twice.** A `with` body has one entry and one exit; the generator cannot offer another resource after the body ends:

```python
from contextlib import contextmanager

@contextmanager
def session():
    yield "first"
    yield "second"

with session() as value:
    print(value)
```

```text
first
RuntimeError: generator didn't stop
```

Use one `yield` with cleanup after it in `finally`. If several resources are needed, put them in a tuple or nest context managers.

**Unintentionally swallowing a body error.** Catching and passing makes the caller think the work succeeded:

```python
from contextlib import contextmanager

@contextmanager
def session():
    try:
        yield
    except ValueError:
        print("ignored")

with session():
    raise ValueError("failed")
print("after")
```

```text
ignored
after
```

If the context only needs cleanup, use `finally` or re-raise after logging. Suppress an error only when the context manager's public contract says it handles that error.

## Edge cases and ownership

If acquiring a resource raises before `yield`, the `with` body never runs; cleanup of partially acquired resources remains the context manager's responsibility. On normal completion, `finally` still cleans up. If the body raises, `finally` cleans up and the error continues outward unless deliberately suppressed. Nested context managers exit in reverse order of entry. With a file or lock, do not return a short-lived object and then use it after `with`; return processed data or have callers consume an iterator while the context remains open.

## Summary

- `with` gives a resource a clear entry, use, and exit boundary.
- With `@contextmanager`, code before `yield` prepares, `yield` supplies a value, and `finally` cleans up.
- Cleanup still runs when the body raises an exception.
- A generator-based context manager must yield exactly once on a successful path.
- Do not swallow a body error unless handling it is part of the public contract.

The next lesson examines another data boundary: encoding text to bytes and decoding it as UTF-8.
