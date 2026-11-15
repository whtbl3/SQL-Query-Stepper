---
schema_version: 1
title: "Producing Values with yield"
description: "Write a generator that filters one record at a time."
---

# Producing Values with yield

## Produce each value when requested

An ordinary function runs through to `return` and finishes. A function containing `yield` behaves differently: calling it creates a **generator object**, but its body does not run yet. Each request through the iterator protocol runs the function to a `yield`, returns one value, and pauses there. The next request resumes from that position.

Generators fit data that need not be collected in a list before processing. A generator is still an iterator: it has state, can be consumed, and raises `StopIteration` when exhausted.

## Follow two requests for values

```python
def words():
    print("start")
    yield "red"
    yield "blue"

stream = words()
print("created")
print(next(stream))
print(next(stream))
```

```text
created
start
red
blue
```

`"created"` appears before `"start"`: `words()` only creates the generator. `"start"` is printed when `next(stream)` runs for the first time. After returning `"red"`, the function pauses at the first `yield`. The next call advances it to the second `yield`.

## A generator keeps position and local state

When execution pauses at `yield`, Python preserves the position in the function and the local variables it still needs. The next `next` call resumes after that `yield`; it does not restart at the top. A counter incremented before each yield therefore retains its value across requests. This state belongs to each generator object. Two calls to `words()` create separate objects with separate progress, even though both use the same function definition.

`yield` differs from `return`. A yield sends out a value and leaves the function resumable; a return finishes the generator. At natural completion the iterator protocol reports `StopIteration`. A `for` loop treats this as normal completion, while a direct `next` call exposes the exception. `next(stream, default)` can provide a fallback if you want one.

## Filter a source line by line

```python
def nonempty(lines):
    for line in lines:
        cleaned = line.strip()
        if cleaned:
            yield cleaned

print(list(nonempty([" red ", " ", "blue\n"])))
```

```text
['red', 'blue']
```

`nonempty` produces each cleaned string as the source is traversed. `list(...)` deliberately consumes the entire generator here so we can inspect the result; processing each value in a `for` loop needs no such list. With large sources, that memory difference matters.

Do not confuse a generator function with a generator object. The function can be called repeatedly to create independent generators. A generator object that has reached the end does not restart itself. Call the function again for a new traversal.

## Lazy does not mean free

A generator often saves memory because it does not hold every result, but every requested value still has to be computed. `nonempty(lines)` strips nothing when called. `list(nonempty(...))` drives it to completion and builds a result list. A loop that handles each yielded line immediately can avoid holding that list. The memory advantage disappears if a later step collects everything anyway.

Errors in a generator body can appear late. The call that creates the generator succeeds; an exception appears only when iteration reaches the failing line. When debugging, inspect where the source is consumed. If the source is a file that closed before the generator starts reading, iteration will fail even if generator creation happened inside the `with` block.

## Ownership and repeated passes

One generator object is one-pass. If two functions receive the same object, the first may consume values the second expected. For two passes, create two generators from a revisitable source or deliberately materialize a small source as a list. This trades memory for repeatable access. Avoid silently collecting a very large or infinite source.

Check: after `stream = words()` and one `next(stream)`, `list(stream)` is `["blue"]`. It does not print `"start"` again because execution resumes after the first `yield`.
## Variation: two generators have independent positions

Two calls to one generator function make separate cursors. Advancing one object does not advance the other:

```python
def numbers():
    yield 1
    yield 2

first = numbers()
second = numbers()
print(next(first))
print(next(first))
print(next(second))
```

```text
1
2
1
```

After two calls to `next(first)`, `first` is past value 2. `second` has only just started, so it still returns 1. The function definition is shared, while the pause position and local state belong to each generator object.

## Three mistakes from consuming a source

**Calling `next` after exhaustion.** A `for` stops quietly, while direct `next` exposes the iterator protocol signal:

```python
def one():
    yield "A"

stream = one()
print(next(stream))
print(next(stream))
```

```text
A
StopIteration
```

If exhaustion is normal, use `next(stream, "done")` for a default or iterate with `for`. Do not expect another `next` on an exhausted object to restart it.

**Iterating over one generator twice.** The first pass takes every value, leaving the second empty:

```python
def numbers():
    yield 1
    yield 2

stream = numbers()
print(list(stream))
print(list(stream))
```

```text
[1, 2]
[]
```

For two independent passes, call `numbers()` twice or materialize a list when data is small enough. `list(stream)` does not copy a generator for reuse; it consumes it.

**Creating a generator while a file is open, then using it after closure.** The generator body runs only when consumed, possibly later than the file's lifetime:

```python
from io import StringIO

file = StringIO("A\n")
def lines():
    for line in file:
        yield line.strip()

stream = lines()
file.close()
print(next(stream))
```

```text
ValueError: I/O operation on closed file.
```

Consume the generator inside `with` while the file remains open, or have the generator function own the `with` block around its `yield` loop. Calling `lines()` is not when the file is read.

## Edge cases and limits

A generator that reaches no `yield` is exhausted as soon as it is iterated; `list(stream)` is `[]`. `next(stream, default)` supplies the default only on exhaustion and does not add a value to the generator. Calling `list()` on a huge or infinite source loses the memory advantage and may never finish. Exceptions in a generator body appear when `next` reaches the bad line, not at object creation. Define who owns a source and when it closes.

## Summary

- Calling a generator function makes an object; its body runs when a consumer requests a value.
- `yield` emits a value and keeps the position and local state for the next request.
- A generator object is consumed in one pass; create a new one to iterate again.
- `StopIteration` signals exhaustion to `next`, while `for` handles it to stop.
- Keep a source such as a file open throughout generator consumption.

The next lesson uses `itertools` to chain, limit, and batch iterators while keeping demand-driven value retrieval.
