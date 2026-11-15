---
schema_version: 1
title: "Lookup with dict and Deduplication with set"
description: "Look up values by key and count unique elements."
---

# Lookup with dict and Deduplication with set

A dict and a set may both begin with `{`, but they organize data for different operations. A **dict** maps keys to values. A **set** keeps distinct elements without associating a separate value with each one.

```python
colors = {"red": 3, "blue": 2}
print(colors["red"])
print(colors.get("green"))
```

```text
3
None
```

Square brackets look up a value by key and raise `KeyError` when the key is absent. `get()` returns `None` for a missing key unless you specify a fallback. With a dict, `in` tests **keys**, not values: `"red" in colors` is `True`.

## A dict finds values by key

With `colors = {"first": "red", "second": "blue"}`, `colors["first"]` gives `"red"`; the key `"first"` is a string, not a numeric position. Assigning `colors["first"] = "green"` replaces the value for an existing key. Assigning an absent key adds a new pair. `len(colors)` counts key–value pairs, not characters or distinct values.

Keys must be unique. If a literal repeats a key, the later value wins. The code runs, but the earlier value is replaced. When a key may be absent, `get()` accepts a default such as `colors.get("third", "unknown")`. By default it returns `None` both for an absent key and for a present key whose value is `None`; use `"third" in colors` to distinguish them. For a required key, bracket lookup and its `KeyError` can reveal bad data sooner.

Modern Python dicts preserve insertion order, but the central question is still “which value belongs to this key?” Use `items()` to iterate over key–value pairs. An empty dict is `{}` and can receive pairs by assignment to keys.

## A set removes duplicates

```python
names = ["Maya", "Leo", "Maya"]
unique = set(names)
print(len(unique))
print("Maya" in unique)
```

```text
2
True
```

`set(names)` creates a set from the list's elements. The two occurrences of `"Maya"` become one element. A set has no position to read by index, and its display order should not be used as a deterministic result.

## A set records membership

`{"red", "red", "blue"}` contains two distinct elements, so its length is 2. With `a = {"red", "blue"}` and `b = {"blue", "green"}`, `a & b` is their intersection containing `"blue"`; `a | b` is their union of three colors; `a - b` contains only `"red"`. These operations depend on membership rather than position. Use `set()` for an empty set; `{}` creates a dict.

Union, intersection, and difference compare groups of values. But a set discards repeated occurrences. If two occurrences of `"red"` represent two elements that must be counted separately, retain a list. Choose a collection by the information it must preserve, not merely by its short syntax.

## Choose based on the question

If you need to find which value belongs to a key, a dict preserves that relationship. If you only need to test membership or count distinct elements, a set expresses that more directly. The practice task counts unique names; try empty input to check whether `len(set(...))` gives the predicted `0`.

## Keys and elements must be stable

Dict keys and set elements must support stable lookup. Strings, numbers, and suitable tuples commonly work; a mutable list does not. If a list changed after entering a set, reliably locating it would be difficult, so Python rejects it with `TypeError`. Predict the type of `{"a": 1}`, the type of `{"a", "b"}`, and the length of `{"a", "a"}` before checking.

Answers: `{"a": 1}` is a `dict` because the colon makes a key–value pair. `{"a", "b"}` is a `set` of elements. `len({"a", "a"})` is 1 because a set keeps one occurrence of a repeated value. The colon and uniqueness rule explain the differences.
## Three errors that distinguish the structures

**Using `[]` for a missing key.** A dict does not return `None` automatically for this form of lookup:

```python
stock = {"pen": 3}
print(stock["book"])
```

```text
KeyError: 'book'
```

If absence is normal, use `stock.get("book", 0)` for a default. If the key is required, retain `[]` so invalid data surfaces instead of silently using `0`. `get` and `[]` are not entirely equivalent spellings.

**Using a list as a key or set element.** A mutable list is not hashable:

```python
counts = {}
counts[["red", "blue"]] = 1
```

```text
TypeError: unhashable type: 'list'
```

If the color pair is a stable value, use a tuple `("red", "blue")` as the key. If order does not matter, choose another representation before using it as a key; do not casually turn the list into a string and depend on its display format.

**Reading a set like a list.** A set has no index or positional order for access:

```python
names = {"Maya", "Leo"}
print(names[0])
```

```text
TypeError: 'set' object is not subscriptable
```

Use a list if positions and duplicates matter. If you need a fixed display order from a set, `sorted(names)` makes a sorted list; do not rely on the order in which a set prints.

## Edge cases to distinguish

A dict with a key whose value is `None` differs from a dict missing that key, although `get(key)` can return `None` for both. Check `key in mapping` when presence matters. `{}` is an empty dict; an empty set requires `set()`. Dict keys are unique: assigning the same key twice **replaces** the old value without increasing `len`. A set also retains each element once. To count occurrences, use a dict of counts rather than a set. With empty input, `len(set([]))` and `len({})` are both `0`, but the types still answer different questions.

## Summary

- A dict maps keys to values; a set keeps membership of distinct elements.
- `mapping[key]` raises `KeyError` on absence; `get` can supply a default.
- Dict keys and set elements must be hashable, so mutable lists cannot be used directly.
- `{}` is an empty dict, while `set()` is an empty set.
- Do not use an index or print order to understand a set; choose a list if position matters.

The next lesson uses comparisons to produce `True` or `False` from stored data.
