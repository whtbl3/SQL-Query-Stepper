---
schema_version: 1
title: "List Comprehensions"
description: "Rewrite a simple filtering loop as a comprehension."
---

# List Comprehensions

## When a loop's purpose is to build a list

To keep scores of at least 15, you could create an empty list, loop, test each score, and append qualifying values. That remains a good explicit approach.

A **list comprehension** expresses this construction as one expression containing the output value, source traversal, and optional filter. Read it by data flow rather than strictly left to right.

```text
scores
  ↓ take each score
score >= 15?
  ├─ no → skip
  └─ yes → put score in the new list
```

For `[score for score in scores if score >= 15]`, start with `for`, apply `if`, then evaluate the leading expression. That expression could be `score + 5` while the filter still examines the original score.

Square brackets build the entire result list immediately. The expression traverses the source and creates another list object.

## Follow one execution

```python
scores = [14, 15, 21]
passed = [score for score in scores if score >= 15]
print(passed)
```

```text
[15, 21]
```

For 14 the filter fails. For 15 and 21 it succeeds, so the leading expression puts the score itself into the new list. The original list still has all three scores.

## Filtering and transformation are separate

The filter still keeps scores of at least 15, but the output expression adds a bonus. Printing the source confirms that this arithmetic does not replace its items.

```python
scores = [14, 15, 21]
awarded = [score + 5 for score in scores if score >= 15]
print(scores)
print(awarded)
```

```text
[14, 15, 21]
[20, 26]
```

14 is rejected; the remaining values become 20 and 26. Adding integers does not mutate the originals. For mutable data, inspect whether the expression itself performs a mutation.

## A new list does not mean copied elements

A comprehension creates a new outer list. If its output expression reuses mutable objects, the result can share those objects with the source. Integer examples avoid in-place mutation, but dictionary records require a deliberate sharing or copying choice.

Python 3 comprehension variables do not leak into the enclosing scope. Calls inside the expression can still have side effects, however.

## Shorter is not always clearer

A normal loop often reads better when processing includes logging, exception handling, or several decisions. Avoid comprehensions merely to call `print`, which builds an unused list of `None` results.

Set and dictionary comprehensions construct other collection types. Choose based on uniqueness, ordering, and key/value needs, not brevity alone.

Advanced introduces generator expressions that produce items without immediately building a full list. For now, use a comprehension when a short transformation and filter convey the whole requirement; expand it when readers would need to decode a dense line.
