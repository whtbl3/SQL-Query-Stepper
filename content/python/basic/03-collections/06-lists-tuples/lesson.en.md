---
schema_version: 1
title: "Lists and Tuples"
description: "Access an item by position and group two values into a record."
---

# Lists and Tuples

Lists and tuples are both **sequences**: their elements have an order and can be read by index. Python counts from `0`; a negative index counts backward from the end. The main difference is that a list is **mutable**, while a tuple is **immutable**.

```python
colors = ["red", "green", "blue"]
print(colors[0])
print(colors[-1])
print(colors[1:])
```

```text
red
blue
['green', 'blue']
```

`colors[1:]` is a **slice** beginning at index `1` and continuing to the end. It produces a new list. An out-of-range index raises `IndexError`, so check a sequence's length before reading an uncertain position.

## Order and position

Order contributes to the value: `["red", "blue"]` and `["blue", "red"]` are not equal even though they contain the same colors. If `colors = ["red", "blue", "red"]`, both occurrences of `"red"` remain at indices `0` and `2`. `len(colors)` is 3, not 2. Counting elements differs from counting distinct values.

Slicing follows the string rule: the stop position is excluded. `colors[0:2]` makes a list with the first two elements. A slice creates a new list; it does not delete elements from the original. An out-of-range index raises `IndexError`, while an out-of-range slice usually stops at the sequence boundary. Predict the result's type as well: `colors[0]` is a string; `colors[0:1]` is a list containing one string.

## Changing a list

`append()` adds an element to the end of a list. It changes that list and returns `None`; do not assign the result of `append()` to the name through which you intend to keep the list.

```python
colors = ["red", "green"]
colors.append("blue")
colors[0] = "yellow"
print(colors)
```

```text
['yellow', 'green', 'blue']
```

Both the index assignment and `append()` modify the object referred to by `colors`. Other names referring to that same list will see the change; the next lesson examines this carefully.

## What can mutable and immutable containers do?

`append()` adds exactly one element. `colors.append(["black", "white"])` adds the inner list as one element, not two strings. `extend(["black", "white"])` adds each element of that iterable. Both methods change the list in place and return `None`, so `colors = colors.append("green")` makes `colors` refer to `None`.

A tuple is immutable: you cannot assign `items[0] = ...` or call `append()` on it. Yet an object *inside* a tuple may itself be mutable. If one tuple element is a list, you can still change that list. The tuple prevents replacing its element positions, not every change to a referenced object.

## A tuple keeps its elements

```python
colors = ("red", "green")
print(colors[0])
print(len(colors))
```

```text
red
2
```

You can read a tuple by index, but cannot write `colors[0] = "yellow"`. The practice task uses a list to add an element and read its ends. Afterward, explain to yourself why the equivalent assignment fails for a tuple.

## Choose by the intended operation

Use a list when elements will be added, removed, or replaced. A tuple communicates that the positions and order of a group should remain stable. Both support indexing and iteration with `for`; their difference is whether the container can be changed.

Predict these results before moving on: after `letters = ["a", "b"]`, what is `len(letters)` after `letters.append("c")`? Is `letters[0:1]` a string or list? With `pair = ("a", "b")`, can you read `pair[0]`, and can you assign `pair[0] = "c"`? These questions separate reading from changing a sequence.

Answers: after `append("c")`, the list has three elements. `letters[0:1]` is the list chứa `"a"`, while `letters[0]` is a string. `pair[0]` reads `"a"`, but assigning to that position raises `TypeError` because a tuple cannot replace an element. Being able to read an element does not imply that you can change it.
## Three errors to read from tracebacks

**Reading an index that does not exist.** A two-element list has only `0`, `1`, `-1`, and `-2` as valid indices:

```python
colors = ["red", "blue"]
print(colors[2])
```

```text
IndexError: list index out of range
```

Use a valid index or check `len(colors)` before reading a position supplied by input. In contrast, `colors[2:5]` returns an empty list rather than raising; indices and slices have different boundary rules.

**Assigning the result of `append`.** The method changes the list in place and returns `None`:

```python
colors = ["red"]
colors = colors.append("blue")
print(colors[0])
```

```text
TypeError: 'NoneType' object is not subscriptable
```

Call `colors.append("blue")` on its own line. Then `colors` is still the list `['red', 'blue']`. If you need a new list without changing the old one, concatenation or slicing means something different from `append`.

**Assigning a tuple position.** A tuple supports indexed reads but not replacing an element:

```python
pair = ("red", "blue")
pair[0] = "green"
```

```text
TypeError: 'tuple' object does not support item assignment
```

Use a list when positions need to change. If a tuple represents a stable pair, make a new tuple and assign the name `pair` to it; the old container cannot be changed in place.

## Edge cases and choice

A one-element tuple needs a comma: `("red",)` is a tuple, while `("red")` is just a parenthesized string. An empty list and tuple both have `len(...) == 0`; reading their first element raises `IndexError`. Negative indices still have bounds: `colors[-3]` is invalid for a two-element list. A slice beyond the boundary usually shrinks to available elements, which can be useful for an optional segment. Do not use it when an invalid index must be detected. Choose a tuple when the number and meaning of positions are stable, and a list when elements will be added or replaced.

## Summary

- Lists and tuples are ordered sequences readable through indices and slices.
- An out-of-bounds index raises `IndexError`; a slice beyond bounds can return a shorter or empty segment.
- `append` mutates a list and returns `None`; `extend` adds each element of an iterable.
- Tuple positions cannot be reassigned; a one-element tuple needs a comma.
- Choose the container based on required operations, not only on its printed appearance.

The next lesson explores list copying and why two names sometimes observe the same change.
