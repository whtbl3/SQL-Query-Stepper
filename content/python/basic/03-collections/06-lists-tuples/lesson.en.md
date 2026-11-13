---
schema_version: 1
title: "Lists and Tuples"
description: "Access an item by position and group two values into a record."
---

# Lists and Tuples

## When separate names stop helping

You could use `score_1`, `score_2`, and `score_3` for three rounds. A fourth round requires another name. Finding the last round or counting rounds becomes awkward because separate names do not directly express a collection.

A **list** holds multiple items in order. In `[10, 15, 12]`, brackets surround the items and commas separate them. `scores` refers to the whole list, and each item has a position.

```text
Index        0     1     2
Value       10    15    12
                        ↑
                   position -1
```

Positions start at zero. Negative indices count from the end, so `scores[-1]` retrieves the last item without knowing the list's length. `len(scores)` counts items. Lists preserve order and allow duplicates, which matters when two rounds have the same score.

`scores.append(20)` adds an item at the end by modifying the existing list. This differs from creating a new variable for every round or rebinding `scores` to another list.

## Follow one execution

```python
scores = [10, 15, 12]
scores.append(20)
print(scores[0])
print(("An", scores[-1]))
```

```text
10
('An', 20)
```

Before append, the last round has 12 points. After append, index -1 reads 20 while index 0 still reads 10. The tuple on the last line takes the name and current last score when that line runs.

## Appending differs from replacing

A list stores references by position. Replacing its first item and appending a new one affect the same list in different ways, particularly its length.

```python
scores = [10, 15]
scores[0] = 12
print(scores, len(scores))
scores.append(20)
print(scores, len(scores))
```

```text
[12, 15] 2
[12, 15, 20] 3
```

Replacement leaves two items; appending makes three. Decide whether you are correcting an existing round or recording a new one. Valid syntax alone cannot choose the business meaning.

## Reading, changing, and slicing

`scores[0] = 11` replaces the first item. `scores[0:2]` creates a list containing positions zero through one. A single-item index must exist: `scores[10]` raises `IndexError` for a four-item list. A slice can stop at the end even when its requested endpoint is larger.

`append()` modifies the list and returns `None`, commonly used to represent the absence of a useful result. Do not write `scores = scores.append(20)`: that rebinds `scores` to `None` after modifying the list.

## When a tuple fits

`("An", scores[-1])` groups a name and score into a two-part record. This is a **tuple**. It preserves order but does not allow its element references to be replaced. Here it describes fixed roles rather than a growing series of rounds.

The comma creates the tuple. A single-item tuple needs `(10,)`; `(10)` is just the number. Given `record = ("An", 20)`, `name, score = record` unpacks its two items. This simple form requires matching item and name counts.

A tuple neither validates the meaning of its fields nor freezes mutable objects inside it. Advanced copying lessons revisit that boundary. For now, use a list for a collection that needs updates and a tuple for a fixed group of positions.
