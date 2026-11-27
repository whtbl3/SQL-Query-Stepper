---
schema_version: 1
title: "List Comprehensions"
description: "Rewrite a simple filtering loop as a comprehension."
---

# List Comprehensions

You have a list of color names and need a new list containing only names longer than three characters, written in uppercase. The familiar solution creates an empty list, loops over each name, checks its length, and calls `append`. That solution is correct and remains useful. But when a loop exists only to build one new collection, a reader must pass through several control-flow lines to discover the intended result. A list comprehension brings the question “what belongs in the new list?” into one expression.

A `for` loop can do many things. When its entire purpose is to build a new list from an iterable, a **list comprehension** expresses that intent more compactly. Read it as a traversal with a result: take each element, optionally filter it, and produce an element for a new list.

## Model and syntax

A **comprehension** is an expression that builds a collection by traversing a source. For a list, the basic form is `[value_expression for item in source if condition]`. Python traverses `source` in order and binds each element to `item`. If there is a trailing `if condition`, only iterations for which it is true remain. `value_expression` produces the element added to the new list.

```text
source → get item → test if (if present) → evaluate value_expression → new list
```

The trailing `if` *filters* and may make the result shorter than the source. By contrast, `A if condition else B` at the front selects a value for **every** element, usually keeping the count unchanged. You cannot swap these two positions casually. To read a comprehension, start at `for` to find the source, continue to `if` to see which values are dropped, and finally read the expression at the front.

## From loop to comprehension

The source iterable need not be a list: a string, tuple, or `range` can also be traversed. A list comprehension still produces a list even when the source has another type. The source is traversed when the comprehension runs, in its iterable order. A one-pass source such as a generator, which you will study later, may be consumed during that traversal.

```python
words = ["red", "blue", "green"]
lengths = []
for word in words:
    lengths.append(len(word))
print(lengths)

print([len(word) for word in words])
```

```text
[3, 4, 5]
[3, 4, 5]
```

In `[len(word) for word in words]`, the `for` portion gives the source and traversal order; `len(word)` gives the value added to the result. The comprehension creates a new list and does not modify `words`.

In the loop version, `lengths = []` creates the target and `append` adds `3`, `4`, then `5`. The comprehension performs the same three iterations while creating and returning its own target list. It does not transform `words` in place. Print `words` after either version and the three original strings are still present.

A condition can appear at the end:

```python
words = ["red", "blue", "green"]
print([word.upper() for word in words if len(word) > 3])
```

```text
['BLUE', 'GREEN']
```

Python checks `len(word) > 3` for each element. Only passing elements are transformed with `upper()` and added to the result. If none pass, the result is `[]`.

| `word` | `len(word) > 3` | Included? | New value |
| --- | --- | --- | --- |
| `"red"` | `False` | No | — |
| `"blue"` | `True` | Yes | `"BLUE"` |
| `"green"` | `True` | Yes | `"GREEN"` |

Change one part at a time to see how the expression adapts. With `["a", "bb", "ccc"]` and `len(word) > 2`, `[word.upper() for word in words if len(word) > 2]` produces `["CCC"]`. Remove `if` and it produces `["A", "BB", "CCC"]`. Keep `if` but use `len(word)` as the front expression and the result is `[3]`. Each variation changes a single part of the formula, exposing which part filters and which creates values.

Do not force every loop into a comprehension. If the body needs many steps or branches, or mainly creates side effects such as `print()`, a `for` loop is often clearer. Here the comprehension fits because the question is precise: *what belongs in the new list?* Set and dict comprehensions follow the same idea while producing other collections; we will recognize them when needed.

## Read in data processing order

The reliable reading starts at `for word in words`: each iteration binds an element to `word`. If a trailing `if` appears, its condition decides whether the element continues. The expression at the front creates the result value. In `[word.upper() for word in words if len(word) > 3]`, `"red"` is removed before `upper()` runs; `"blue"` produces `"BLUE"`. The resulting list follows source iteration order. A comprehension does not sort, alter the source list, or retain elements that fail the condition.

A trailing `if` and an `if ... else ...` within the expression have different jobs. `[word for word in words if len(word) > 3]` filters, so the list can become shorter. `[word.upper() if len(word) > 3 else word for word in words]` creates one value per element, so length stays the same. When you see `else`, find the value produced by that branch; when you see `if` after `for`, find which elements are omitted. If the source is empty, both produce `[]` because no iteration occurs.

## Choose the result collection

`[...]` creates a list when order and repeated values matter. `{expression for ...}` creates a set, so duplicates merge and there is no list order to rely on. `{key: value for ...}` creates a dict; if several elements produce the same key, the latest assignment wins. If two words have equal length and you need to retain both, a set of lengths loses information. If you need to look up a word by a key, a dict may fit better than a list. The data you need to preserve determines the collection type, not the number of characters saved.

The expression in a comprehension still runs for each retained element. If it calls a function with a side effect, compact syntax does not remove that effect; it makes it harder to notice. A multiline `for` loop reads better when you need logging, per-element error handling, or several intermediate steps. You can check your understanding by rewriting a comprehension as a `for` loop with `append()`. With repeated values and one element that fails the condition, both versions must produce the same order and element count; otherwise, the condition is probably in the wrong place.

## Three common mistakes

The first mistake is putting a filtering `if` where a conditional value expression belongs, but omitting `else`. Python cannot complete the expression at the front:

```python
words = ["red", "blue"]
print([word.upper() if len(word) > 3 for word in words])
```

```text
Traceback (most recent call last):
SyntaxError: expected 'else' after 'if' expression
```

If the goal is to *drop* short names, place `if` after `for`:

```python
words = ["red", "blue"]
print([word.upper() for word in words if len(word) > 3])
```

```text
['BLUE']
```

The second mistake is assuming the comprehension's `word` remains available outside it. In Python 3, its iteration name has its own scope:

```python
words = ["red"]
upper = [word.upper() for word in words]
print(word)
```

```text
Traceback (most recent call last):
NameError: name 'word' is not defined
```

Read the result from the new list, or use a multiline `for` loop if you need to retain the iteration name:

```python
words = ["red"]
upper = [word.upper() for word in words]
print(upper[0])
```

```text
RED
```

The third mistake is assuming every element is a string. `len(None)` is invalid, and the error stops the whole comprehension:

```python
words = ["red", None]
print([len(word) for word in words])
```

```text
Traceback (most recent call last):
TypeError: object of type 'NoneType' has no len()
```

If `None` means data to skip, filter it before computing length:

```python
words = ["red", None]
print([len(word) for word in words if word is not None])
```

```text
[3]
```

Do not add a filter automatically. If `None` means “unknown,” you may need to preserve a placeholder instead of removing it. The data's meaning determines how to handle the missing value.

## Boundaries and choosing a form

An empty source produces `[]` without running either the condition or the front expression. Repeated values in the source remain repeated if they pass the filter; a comprehension does not deduplicate. A very large source still creates the entire result list in memory. If you only need to process each item and discard it, a `for` loop may be clearer and avoid retaining a list. Generator expressions will come later when you need to produce values gradually.

Set and dict comprehensions use the same traversal model but build different collections. `{len(word) for word in words}` may merge repeated lengths, while `{word: len(word) for word in words}` builds a mapping by word. Choose the enclosing punctuation according to the information to keep, not the number of code characters saved. With several branches, per-record error handling, or side effects, a few explicit `for` lines are usually easier to inspect than a long comprehension.

## Takeaways

- A list comprehension has the form `[expression for item in source if condition]`; the trailing `if` filters.
- Read from the `for` source through the `if` condition, then to the expression that creates a value.
- A front `if ... else` selects a value for each element and differs from a trailing filter.
- A list comprehension builds a new list and preserves order and duplicates among selected source elements.
- Its iteration name is not an ordinary local name available outside the comprehension.
- Use a clear `for` loop when logic is long, has several side effects, or needs error handling per item.

Next, we will place functions and data in a separate module. The same expression can live in another file, but you will need to understand when that module runs and where its names are found.
