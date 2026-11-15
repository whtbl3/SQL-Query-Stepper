---
schema_version: 1
title: "Iterators with iter and next"
description: "Track iteration progress and detect exhaustion."
---

# Iterators with iter and next

You have a list of scores and want to process one score when needed without taking the first score again at every function call. A `for` loop hides progress helpfully, but sometimes you need to request exactly one value and retain the reading position for the next step. Calling `iter(scores)` afresh each time starts at the beginning. We need to understand which object holds the **current position**.

## How does a `for` loop request values?

A `for item in source` loop works with many kinds of source: a list, file, generator, or custom collection. Python does not need to know where the data lives. It asks `iter(source)` for an **iterator**, then calls `next()` on that iterator whenever it needs another element. When no elements remain, the iterator raises `StopIteration`; the `for` loop treats that signal as normal completion.

Two roles sit behind this syntax. An **iterable** can supply an iterator through `__iter__`. An **iterator** keeps the current position, provides `__next__` for one value at a time, and normally has `__iter__` returning itself. `__next__` cannot use `None` as its end marker because `None` may be valid data. The protocol separates a data source from step-by-step traversal, letting one loop form work with many sources.

Think of the list as a notebook and the iterator as a bookmark. The notebook is not consumed, but the bookmark advances after each read:

```text
values (iterable): [red, blue]
cursor (iterator): position 0 → position 1 → position 2 → StopIteration
```

**Exhaustion** is the state of an iterator that has no values left. It is different from an element whose value is `None` or an empty string. An exhausted iterator generally stays exhausted; to read a list again, obtain a new iterator from that list. The bookmark model helps predict what happens when two functions receive the same cursor.

## Syntax beneath a `for` loop

`cursor = iter(source)` asks the source for an iterator. `value = next(cursor)` requests the next element; at exhaustion, Python raises `StopIteration`. `next(cursor, default)` returns `default` instead. `for value in source` obtains an iterator and calls `next` for you, treating `StopIteration` as ordinary completion. None of these forms copies the source data; what the iterator keeps is reading progress.

## Move a cursor through a list

`iter(values)` creates a cursor over the list. The first `next` reads the first element and advances the cursor; the second continues from there.

```python
values = ["red", "blue"]
cursor = iter(values)
print(next(cursor))
print(next(cursor))
```

```text
red
blue
```

The cursor is now exhausted. Another `next(cursor)` raises `StopIteration`, while `next(cursor, "done")` returns `"done"`. A default is useful when requesting an optional value outside a `for` loop; choose one that cannot be confused with valid data. A parsing failure such as `ValueError` is different. Do not convert it to `StopIteration`, or the loop may silently treat bad data as the end.

Line by line, `iter(values)` positions the cursor before `"red"`. The first `next(cursor)` returns `"red"` and leaves it before `"blue"`; the second returns `"blue"` and leaves it at the end. The source list still has both elements. This table separates returned values from cursor state:

| After the operation | Value returned | Next position |
| --- | --- | --- |
| `iter(values)` | iterator | `"red"` |
| first `next(cursor)` | `"red"` | `"blue"` |
| second `next(cursor)` | `"blue"` | exhausted |

Change the source to an empty list and supply a default. Both requests receive your chosen end value:

```python
values = []
cursor = iter(values)
print(next(cursor, "end"))
print(next(cursor, "end"))
```

```text
end
end
```

`"end"` was not added to the list. It is only the return value from `next` when the cursor is exhausted. If real data may also equal `"end"`, choose a different sentinel or handle `StopIteration` explicitly.

## A collection and its cursor have different lifetimes

The list `values` remains intact after two `next` calls. To start over, request a new cursor with `iter(values)`. Two separately created cursors have independent positions:

```python
values = ["red", "blue"]
first = iter(values)
second = iter(values)
print(next(first))
print(next(first))
print(next(second))
```

```text
red
blue
red
```

`first` is at the end while `second` has taken only the first element. A custom collection intended for nested loops should give each loop a fresh cursor. If it always returns one shared cursor, the inner loop may consume elements the outer loop expected. A network stream, by contrast, may legitimately be one-pass. Both interfaces can work if callers understand whether revisiting is possible.

A quick clue is `iter(source) is source`: the source is likely an iterator itself, so passing it to several functions shares progress. If `iter(source)` returns a new object each time, the source may support multiple passes. This is only a clue; read the source's contract, especially when it owns a file or connection.

## Writing your own iterator

A correct `__next__` returns one value per call, updates its position, and raises `StopIteration` only at true exhaustion. It should not hide a broken record by reporting that the stream ended. An iterator's `__iter__` normally returns `self`, while a collection's `__iter__` may create a fresh iterator. That choice determines whether two `for` loops are independent. The next lesson's generator is a shorter way to produce values under the same protocol.

This minimal iterator keeps its own `position`, returns `self` from `__iter__`, and stops after two values:

```python
class Counter:
    def __init__(self):
        self.position = 0

    def __iter__(self):
        return self

    def __next__(self):
        if self.position == 2:
            raise StopIteration
        self.position += 1
        return self.position

counter = Counter()
print(list(counter))
print(list(counter))
```

```text
[1, 2]
[]
```

The first `list(counter)` calls `iter(counter)`, gets the same `counter`, and requests values until it is exhausted. The second gets that exhausted object and produces an empty list. A reusable collection should generally create a new cursor from `__iter__` instead of returning itself.

## Early exit and source mutation

A `for` loop may end through `break` before its iterator is exhausted. If you retain the cursor and use it afterward, it continues at the next position; it does not restart. Similarly, the next lesson's `islice` may take only a few values and leave the rest in its source. Think of an iterator as a reader holding a bookmark, not as a copy of all data.

Changing a collection while an iterator traverses it can make the reading path surprising. Removing an element ahead of the cursor may skip a value; appending may extend traversal, depending on the collection. To transform data, build a result collection or deliberately traverse a copy. Keep **reading by position** separate from **changing the source structure** during one pass.

## Three common mistakes

**Mistake 1 — calling `next` directly on a list.** A list is iterable but does not itself hold a cursor:

```python
scores = [4, 7]
print(next(scores))
```

```text
TypeError: 'list' object is not an iterator
```

Use `cursor = iter(scores)` and then `next(cursor)`. A `for` loop is clearer if you want every element.

**Mistake 2 — asking for an extra value without a default.** After the last element, `next` signals exhaustion with an exception:

```python
cursor = iter([4])
next(cursor)
print(next(cursor))
```

```text
StopIteration
```

If exhaustion is normal here, use `next(cursor, "end")`; inside a loop, let `for` handle `StopIteration`. Do not catch every exception and treat it as exhaustion.

**Mistake 3 — expecting one cursor to restart.** The program runs, but the second traversal is empty:

```python
values = ["red", "blue"]
cursor = iter(values)
print(list(cursor))
print(list(cursor))
```

```text
['red', 'blue']
[]
```

Call `list(values)` for each traversal, or request a fresh `iter(values)` before the second. A cursor is reading progress, not a copy of the collection.

## Boundaries and limits

`[]` supplies an immediately exhausted iterator; `next(iter([]), default)` returns the default. An iterator may yield `None`, so `None` does not automatically mean the end. For a huge source, an iterator can let you take a portion without building a complete result list, but `list(iterator)` still collects all remaining values in memory. `break` leaves a cursor at its current position. Some sources, such as files and network streams, are one-pass; calling `iter(source)` again may return the same stream rather than recreate old data. Mutating a collection during traversal can also move elements in surprising ways.

## Keep in mind

- An iterable supplies an iterator; an iterator keeps a position and returns values.
- `iter(source)` obtains a cursor; `next(cursor)` advances one step.
- `StopIteration` signals exhaustion, not a data value.
- Repeating a traversal generally requires a new iterator.
- `list(iterator)` collects everything remaining in the cursor into memory.

The next lesson uses `yield` to write an iterator without managing `position` and `__next__` yourself. The rules about progress and exhaustion remain the same.
