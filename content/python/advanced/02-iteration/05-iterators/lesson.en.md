---
schema_version: 1
title: "Iterators with iter and next"
description: "Track iteration progress and detect exhaustion."
---

# Iterators with iter and next

## The source and the reading position are different

Lists and files both support `for`, but a list can start fresh traversals while a stream cursor tracks consumed data. Confusing the source with its current position can make a second loop unexpectedly empty.

An **iterable** supplies an iterator. An **iterator** tracks traversal state and supplies the next item. `iter(source)` obtains one; `next(cursor)` advances it.

```text
Source [4, 7]
    ↓ iter(...)
Iterator at start
    ↓ next → 4
Iterator after first item
    ↓ next → 7
Iterator at end
    ↓ next → exhausted
```

`for` repeatedly requests items until the iterator signals exhaustion. A source therefore need not be a list; it needs the iteration protocol.

The second argument to `next` is the fallback after exhaustion. Without it, exhaustion raises `StopIteration`, which a `for` loop handles as normal completion.

## Follow one execution

```python
cursor = iter([4, 7])
print(next(cursor))
print(next(cursor))
print(next(cursor, "end"))
```

```text
4
7
end
```

The first next takes 4. The next call uses the same cursor and gets 7. The third reaches the end and returns the fallback end. A new iterator over the same list has a separate starting position.

## Continue from the current iterator position

After one `next`, materializing the remaining iterator does not replay the first item. Printing the source distinguishes consumption from deleting list items.

```python
source = [4, 7, 9]
cursor = iter(source)
print(next(cursor))
print(list(cursor))
print(list(cursor))
print(source)
```

```text
4
[7, 9]
[]
[4, 7, 9]
```

The results are 4, the two remaining values, then no values. The source list is unchanged. Other sources, such as network streams, need not offer an original collection from which to restart.

## Consumption does not rewind

After two calls, both values have been consumed. Later calls return the fallback. A new `iter` on the original list can create an independent traversal, whereas `iter(cursor)` returns the iterator itself under the protocol.

`list(cursor)` consumes all remaining values. Useful for small debugging samples, it can accidentally exhaust data needed later.

## The small protocol behind for

A custom iterator implements `__iter__` and `__next__`; the latter produces an item or raises `StopIteration`. Generators often express this more simply than a manually written iterator class.

An iterator does not guarantee negligible memory usage. A large existing list still occupies memory. The advantage is that consumption need not materialize every derived result at once.

Several consumers also need deliberate coordination because each read advances shared state. Make traversal ownership explicit.
