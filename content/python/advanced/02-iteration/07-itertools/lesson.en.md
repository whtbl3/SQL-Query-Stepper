---
schema_version: 1
title: "Combining, Slicing, and Batching with itertools"
description: "Combine streams and batch them while consuming on demand."
---

# Combining, Slicing, and Batching with itertools

## Work with iterators without collecting everything

`itertools` provides small tools for combining iterables. They usually produce new iterators, so we can compose processing steps without building a list of every result. Three readable starting points are `chain`, `islice`, and `batched`.

`chain(a, b)` yields elements from `a`, then `b`. `islice(source, n)` takes at most the first `n` elements. `batched(source, n)` groups consecutive elements into tuples of at most `n`; the final batch may be shorter.

## Follow a small pipeline

```python
from itertools import batched, chain, islice

codes = chain(["A", "B"], ["C", "D", "E"])
first_four = islice(codes, 4)
print(list(batched(first_four, 2)))
```

```text
[('A', 'B'), ('C', 'D')]
```

`chain` presents two sources as one sequence. `islice` stops after four elements, so `batched` makes two batches. Without `islice`, the last batch would be `('E',)`.

## Each stage pulls only what it needs

Read the pipeline backward from its consumer. `list(...)` requests tuples from `batched`; `batched` requests elements from `islice`; `islice` requests elements from `chain`; `chain` reads the two lists in order. No stage must build an intermediate list of the entire sequence. This is a pull model: the consumer draws values through the stages. After `islice` takes four elements, it asks for no more, leaving `"E"` in `codes` until a later `next(codes)` call.

`islice` over an iterator differs from slicing a list. `values[:4]` constructs a new list from an indexed sequence. `islice(values, 4)` produces an iterator and consumes only when traversed; it also works when the source has no indexes. But a cursor does not regain elements already skipped or consumed just because you call `islice` again. Track the source's position.

## Consumed iterators do not rewind

These tools generally consume their sources as you traverse them. In the example, `codes` has advanced through four elements. A subsequent `next(codes)` returns `"E"`. That differs from constructing a new list and traversing it from the beginning.

When composing steps, trace their order: which source produces values, which step filters or limits them, and which groups them. Batching does not make tasks run concurrently by itself. It only bounds how many elements enter one processing pass; task coordination belongs to the concurrency section.

## A batch is a size boundary

`batched(source, 2)` emits tuples of at most two elements. “At most” matters: the last tuple may hold only one. If a downstream API requires exactly two items per batch, decide what to do with the remainder. In Python 3.12, `batched` does not automatically reject an incomplete final tuple. This lesson targets CPython 3.12; on an older version, check availability of this recently added tool.

Batching may reduce calls to an operation that accepts several items, but it does not by itself run CPU work in parallel or remove record errors. It creates a boundary for the next processing step. In a real pipeline, choose batch size based on memory, an API limit, or the cost of handling each group.

## Bound infinite sources

`chain` can join an infinite source to a second source. If the first never ends, the second is never read. `islice` bounds the result, but values beyond the bound do not appear. Always locate the stopping condition in a pipeline. Calling `list(...)` on an unbounded iterator can keep collecting until resources are exhausted.

Check: after the example, `list(first_four)` is `[]`, `next(codes)` returns `"E"`, and another `next(codes, "done")` returns `"done"`. Each stage has consumed only its share of the source.
## Variation: take what remains in a source

`islice` reads only what its consumer requests, leaving the rest in the source iterator:

```python
from itertools import chain, islice

source = chain(["A", "B"], ["C", "D"])
print(list(islice(source, 3)))
print(list(source))
```

```text
['A', 'B', 'C']
['D']
```

`list(islice(...))` pulls three values through `chain`. `list(source)` continues from the current cursor rather than rebuilding `chain`. A new iteration over a list can restart; an already consumed iterator cannot.

## Three pipeline mistakes

**Batching with size zero.** A group of at most zero elements cannot also make progress through a source:

```python
from itertools import batched

print(list(batched(["A", "B"], 0)))
```

```text
ValueError: n must be at least one
```

Use a positive size, such as `batched(values, 2)`. Validate size at the input boundary so the error message can name a program option or field.

**Reiterating over the same `islice`.** It is a one-pass iterator:

```python
from itertools import islice

first_two = islice(["A", "B", "C"], 2)
print(list(first_two))
print(list(first_two))
```

```text
['A', 'B']
[]
```

If a second pass is required, create another `islice(...)` from a reusable source or keep a result list when data is small. Calling `list()` again on the same iterator does not rewind it.

**Assuming the final batch is always full.** `batched` returns a shorter tuple if the element count is not divisible by size:

```python
from itertools import batched

for batch in batched(["A", "B", "C"], 2):
    print(batch, len(batch))
```

```text
('A', 'B') 2
('C',) 1
```

If downstream processing needs exactly two elements, handle the last batch separately, report an error, or define a padding rule. Do not access `batch[1]` without checking size.

## Edge cases and limits

`chain([], [])` is empty; `islice(source, 0)` yields nothing. `batched([], 2)` yields no batch. With an infinite source, `islice(source, n)` supplies a finite bound before `list()`; calling `list()` directly on an infinite source never reaches an end and consumes growing memory. `chain` reads its first source until exhaustion before moving to the next; an infinite first source prevents later sources from being reached. `batched` bounds records in one group, but does not itself create concurrency or handle record errors.

## Summary

- `chain` yields values from sources in source order.
- `islice` limits values pulled from an iterator without first creating a list.
- `batched` makes tuples of at most `n` elements; the last can be shorter.
- Consumed iterators do not return to their start automatically.
- Put a finite bound before `list()` on a potentially infinite source.

The next lesson moves from iterators to resources: a context manager limits how long a resource is held.
