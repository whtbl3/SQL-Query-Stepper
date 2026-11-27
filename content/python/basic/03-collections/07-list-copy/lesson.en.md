---
schema_version: 1
title: "Assignment and List Copies"
description: "Distinguish binding another name from copying a flat list."
---

# Assignment and List Copies

`=` binds a name to an object; it does not make a copy. With a mutable list, this becomes visible because one change can be observed through multiple names.

```python
first = ["red", "blue"]
second = first
second.append("green")
print(first)
print(second)
```

```text
['red', 'blue', 'green']
['red', 'blue', 'green']
```

`first` and `second` refer to the same list. `append()` changes that object, so both names show `"green"`. Now try a different operation: bind one name to a new list.

```python
first = ["red", "blue"]
second = first
second = ["yellow"]
print(first)
print(second)
```

```text
['red', 'blue']
['yellow']
```

This time `second = ...` changes only which object `second` refers to. `first` still refers to the old list. **Rebinding** a name and **mutating** an object are different actions.

## Two names do not create two lists

The two examples above differ in one action: `second.append("green")` changes a shared object, while `second = ["yellow"]` rebinds one name. Draw two arrows from `first` and `second` to the same list in the first example. In the second, only the `second` arrow moves to a new list. That picture explains why the first pair of printed lines match but the second pair differ.

Use `is` to check identity. `alias is original` is true right after assignment because both names reach the same object. `==` asks whether two lists have equal elements, so separate lists may still compare equal. When a change surprises you, ask whether the names share an object, not merely whether their lists currently have the same contents.

## Making an independent flat list

A full slice, `[:]`, creates a new list from the existing elements:

```python
original = [1, 2]
copy = original[:]
copy.append(3)
print(original)
print(copy)
```

```text
[1, 2]
[1, 2, 3]
```

This is a **shallow copy**. The outer list is new, but its elements are still referenced. For a flat list of numbers or strings, that usually behaves as expected. In a nested list, changing an inner list may still appear through both outer lists; we will examine that later. The practice task adds a score to a copy while keeping the original list unchanged.

## How does a one-level copy work?

`original.copy()`, `list(original)`, and `original[:]` are three ways to create a new outer list. Each goes only one level deep. Distinguish `copied[0] = [9]` from `copied[0].append(9)`: the first replaces position 0 in the new outer list, while the second changes a shared inner list. Bracket assignment and a method call cause different kinds of change.

Consider `rows = [[1, 2], [3, 4]]` followed by `copied = rows.copy()`. `copied` and `rows` are separate outer lists, but `copied[0]` and `rows[0]` are the same inner list. `copied.append([5, 6])` affects only the new outer list; `copied[0].append(9)` changes the inner list held by both. Draw two layers of references when this distinction becomes hard to see.

## Decide what must be independent

Before copying, ask what will change: the outer list, mutable elements within it, or only a name binding? For adding and removing elements from a flat outer list, a shallow copy suffices. If inner lists must change independently, create copies of those objects too; one outer `.copy()` does not satisfy that requirement.

Compare `alias = original`, `copy = original.copy()`, and `same_values = ["red", "blue"]`. Predict `is`, `==`, and the effect of `append()` for each name. These three questions reveal whether assignment and copying are being kept distinct.

Answers: at creation, `alias is original` is `True`; `copy is original` and `same_values is original` are `False`. All three compare equal with `== original` while their contents remain `"red", "blue"`. `alias.append()` changes the list seen through `original`; `copy.append()` changes only the copy; `same_values.append()` changes its separately created list. `is` asks about identity, `==` about contents.
## Two reference layers in nested lists

Run the operation predicted in the explanation above:

```python
rows = [[1, 2], [3, 4]]
copied = rows.copy()
copied[0].append(9)
copied.append([5, 6])
print(rows)
print(copied)
```

```text
[[1, 2, 9], [3, 4]]
[[1, 2, 9], [3, 4], [5, 6]]
```

`rows` lacks the new inner list `[5, 6]` because the outer lists differ. Both see `9` in the first inner list, however. If two layers must be independent, `copied = [row.copy() for row in rows]` works when every `row` is a list. It copies exactly the two known layers, not arbitrary nested data.

## Equal content, different objects

`==` and `is` answer different questions. A copy starts with the same content as its original but is another outer object:

```python
original = ["red", "blue"]
copied = original.copy()
print(copied == original)
print(copied is original)
copied[0] = "green"
print(original[0], copied[0])
```

```text
True
False
red green
```

Read the steps: `.copy()` makes a new outer list; `==` compares elements and finds them equal; `is` checks identity and finds a difference; indexed assignment changes only the new list. This is useful when editing a draft while preserving source data.

## A method call mistake

Writing `.copy` without `()` obtains the method object without calling it:

```python
original = ["red"]
copied = original.copy
copied.append("blue")
```

```text
AttributeError: 'builtin_function_or_method' object has no attribute 'append'
```

Use `copied = original.copy()`. Only then is `copied` a list. This differs from `copied = original`, which still gives a list but the same object. It also differs from `copied = original.append("blue")`, which assigns `None` because `append` does not return a list.

## Edge cases

Copying an empty list still creates a new empty list: the contents are equal but identities differ. With immutable elements such as strings, sharing elements in a shallow copy is usually harmless because a string cannot be mutated in place. With an inner list, mutation becomes visible through both outer lists. When unsure whether an operation changes an object or rebinds a name, examine the left side of `=` and the receiver of a method call.

## Summary

- Assignment adds or changes a reference; it does not copy an object.
- `.copy()`, `[:]`, and `list(original)` make a new outer list.
- A shallow copy keeps references to elements, including mutable inner lists.
- `is` compares identity; `==` compares list content.
- Call `.copy()` with parentheses to receive the new list.

The next lesson turns to dicts and sets, where keys and membership replace indexed lookup.
