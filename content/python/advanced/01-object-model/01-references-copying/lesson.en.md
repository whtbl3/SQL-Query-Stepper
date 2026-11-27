---
schema_version: 1
title: "References and Copying Nested Data"
description: "Distinguish a shallow copy from copying the inner list you plan to edit."
---

# References and Copying Nested Data

You have a list of tag groups. Before changing it, you want a draft in which to try an extra tag; the version in use must stay as it is. `draft = original` seems like the quickest way to make one. There are two names, so they may look like two lists. After changing the draft, however, the original changes too. The question is **which object** was changed, not how many names you wrote.

## What does assignment add?

With `other = original`, Python creates another **name** for the same object. It does not automatically create a new list. If either name uses a method to change that list, the other name sees the change. Rebinding `other` to a different object, however, does not change `original`. That is the difference between **rebinding a name** and **mutating an object**.

For a flat list, `original.copy()` creates a new outer list. Nested data asks us to look one level deeper: elements of the new list may still refer to old objects.

Think of a name as a label on a box and a list as the box. Assignment adds a label to the same box. `list.copy()` makes a new outer box but puts the old contents in it. If one of those contents is another mutable box, both outer boxes still share it:

```text
original ──> outer A ──> inner X
copied   ──> outer B ──> inner X
```

A **shallow copy** creates a new outer container while retaining references to its elements. A **deep copy** descends into nested objects to make suitable copies of them. This sketch is a mental model, not a byte-level memory diagram. It prompts the useful question: which object will the next operation reach?

## Syntax before choosing a copy

`alias = original` binds another name. `copied = original.copy()` calls a list method and receives a new outer list. `copied = deepcopy(original)` requires `from copy import deepcopy` and copies nested objects according to the `copy` module's rules. The parentheses matter: `original.copy` is a method object; `original.copy()` is the result of calling it. None of these forms is automatically right for every data shape. Identify the layer you will change and the layer that must stay independent first.

## A shallow copy stops at the outer level

```python
original = [["red"], ["blue"]]
copied = original.copy()
copied[0].append("green")
print(original)
print(copied)
print(original is copied)
```

```text
[['red', 'green'], ['blue']]
[['red', 'green'], ['blue']]
False
```

The outer lists are different, hence `original is copied` is `False`. But the first element of each still refers to the same inner list. `append()` changes that inner list, so both views show `"green"`.

Follow the lines: `original.copy()` allocates a second outer list, but `original[0] is copied[0]` is still `True`. `copied[0]` finds the shared inner list, and `append()` attaches `"green"` to that object. The two `print` calls display outer A and outer B, each reading inner X at index zero. The final line asks about the identity of the outer lists, not whether their contents compare equal.

| After the line | `original is copied` | `original[0] is copied[0]` | First inner list |
| --- | --- | --- | --- |
| `copied = original.copy()` | `False` | `True` | `["red"]` |
| `copied[0].append("green")` | `False` | `True` | `["red", "green"]` |

Change one operation: `copied[0] = ["green"]` replaces an element in the **new outer list** without mutating the old inner list. When predicting code, ask which level of objects an assignment or method changes.

## Trace identity before choosing a copy

A useful way to read nested code is to draw references rather than count variable names. After `copied = original.copy()`, `original` and `copied` point to different outer lists. At index `0`, however, both lists point to the same inner list. `copied[0].append("green")` follows that reference and mutates the inner object. `copied[0] = ["green"]` replaces a reference in the new outer list. It does not edit the old inner list. The same reasoning works for dictionaries containing lists and objects whose attributes hold mutable collections.

Use `is` to test a claim about identity. `original is copied` concerns the outer lists; `original[0] is copied[0]` concerns the inner lists. `==` asks whether values compare equal. Two separate lists may compare equal now and behave differently after a mutation. This distinction is easy to miss when a test checks only the initial contents.

## A deep copy creates suitable nested objects

`copy.deepcopy()` descends through nested structures and makes the necessary copies. It helps when the copy must remain independent of changes deep inside.

```python
from copy import deepcopy

original = [["red"], ["blue"]]
copied = deepcopy(original)
copied[0].append("green")
print(original)
print(copied)
```

```text
[['red'], ['blue']]
[['red', 'green'], ['blue']]
```

A deep copy is not always needed. It has a cost and may copy more objects than intended. Start by identifying which layers of data need independent changes; understanding references lets you choose the right copying method.

Change one factor: replace an element in the new outer list instead of mutating an inner list. A shallow copy is enough for that operation:

```python
original = [["red"], ["blue"]]
copied = original.copy()
copied[0] = ["green"]
print(original)
print(copied)
```

```text
[['red'], ['blue']]
[['green'], ['blue']]
```

`copied[0] = ...` replaces a reference at index zero in outer B. It does not call a method on inner X, so outer A still points to `["red"]`. Compared with the first example, only one operation changed: `copied[0].append(...)` became `copied[0] = ...`. The location of the change explains the result; the name `copied` alone does not.

## Match the copy to the change you need

Suppose each record is a dictionary with a name and a list of tags. If the only operation is to add or remove records from the outer list, a shallow copy may be enough. If you edit a record's tags and need the original untouched, you must copy that mutable layer as well. You can build a deliberate copy with a comprehension and copies of selected fields, or use `deepcopy()` when the entire mutable graph should be isolated. Start by naming the changes that must not leak across versions.

`deepcopy()` is not a magic promise that every resource can be duplicated. It preserves sharing relationships inside the copied graph, uses a memo to handle cycles, and cannot sensibly duplicate every kind of object, such as an open file handle. For domain objects, constructing a fresh object from chosen fields can make the intended boundary clearer.

## Three mistakes to recognize

**Mistake 1 — treating two names as two copies.** This program runs, but its output shows that `original` changed:

```python
original = [["red"]]
copied = original
copied[0].append("blue")
print(original)
```

```text
[['red', 'blue']]
```

`copied = original` creates an alias. If you need independent changes to the inner list, copy that layer:

```python
original = [["red"]]
copied = [row.copy() for row in original]
copied[0].append("blue")
print(original)
```

**Mistake 2 — making a shallow copy and then mutating an inner list.** The result is the same as the first mistake, although the two outer lists differ:

```python
original = [["red"]]
copied = original.copy()
copied[0].append("blue")
print(original)
```

```text
[['red', 'blue']]
```

If the whole nested structure must be independent, use `deepcopy()`. If only a few fields need independence, copying those fields explicitly can be clearer:

```python
from copy import deepcopy

original = [["red"]]
copied = deepcopy(original)
copied[0].append("blue")
print(original)
```

**Mistake 3 — forgetting to call `copy`.** The second line stores a method object rather than a new list:

```python
original = [["red"]]
copied = original.copy
print(copied[0])
```

```text
TypeError: 'builtin_function_or_method' object is not subscriptable
```

Add `()` before indexing the result:

```python
original = [["red"]]
copied = original.copy()
print(copied[0])
```

## Boundaries of this idea

An empty list has no inner element to mutate; `.copy()` still creates a separate empty list. Sharing an immutable inner value such as a string or integer usually causes no mutation problem because that value cannot be changed in place. With a very large structure, deep copying may cost substantial time and memory; copying only the record you intend to change may be enough. A list can also contain `None`, so do not assume every element offers `.copy()`. In this lesson's practice, the inner lists have a known shape, allowing you to copy the layer you need.

## Keep in mind

- Assignment adds a name; it does not copy an object.
- A shallow copy creates a new outer list but keeps references to its elements.
- Identify whether an operation changes the outer list or an inner mutable object.
- Use `is` to check identity and `==` to check equality.
- Prefer a deliberate copying boundary before copying an entire graph deeply.

The next lesson examines properties: a dot on an object may invoke a method rather than read a plain data slot. Following where Python looks for an attribute will build on the same habit of tracing references.
