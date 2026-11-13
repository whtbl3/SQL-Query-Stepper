---
schema_version: 1
title: "Assignment and List Copies"
description: "Distinguish binding another name from copying a flat list."
---

# Assignment and List Copies

## Two names can modify one list

In the variables lesson, `previous_score = score` preserved the old score when `score` was later updated. You might expect `trial = scores` followed by `trial.append(20)` to behave similarly. The difference is the operation performed afterward.

Integer addition produces a result and assignment rebinds a name. `append()` modifies an existing list. `trial = scores` adds a name for that list; it does not request a copy.

```text
After trial = scores
scores ─┐
        ├──▶ [10, 15]
trial ──┘

After trial.append(20)
scores ─┐
        ├──▶ [10, 15, 20]
trial ──┘
```

Printing through `scores` shows the new item because there is one list viewed through two names.

To experiment without changing the official list, we need a separate outer list. `scores.copy()` makes a shallow copy. For a list containing only integers, this is enough to isolate appending or replacing items in the trial list.

## Follow one execution

```python
scores = [10, 15]
trial = scores.copy()
trial.append(20)
print(scores)
print(trial)
```

```text
[10, 15]
[10, 15, 20]
```

Here copy creates a list with the same initial items. Then append changes the list it is called on. The two print calls place the official and trial lists next to each other to check what was preserved.

## Equal contents need not mean one object

Immediately after copying, lists may look identical. These checks ask about equal contents and shared identity separately. The conditions chapter develops `==` further.

```python
original = [10, 15]
shared = original
copied = original.copy()
print(shared is original)
print(copied is original)
print(copied == original)
```

```text
True
False
True
```

`shared` refers to the original object. `copied` is distinct but initially equal in contents. Matching printed values alone do not establish whether changes will be independent.

## Mutation versus rebinding

After `trial = scores.copy()`, `trial.append(20)` changes the new list. By contrast, `trial = [99]` binds the name to yet another list. Both change what a later use of `trial` reveals, but by different mechanisms. That distinction explains whether another name observes the change.

`is` asks whether two names refer to the same object. `==`, covered in comparisons, asks whether values compare equal. Immediately after copying, two lists can have equal contents while being distinct objects. Memory addresses are unnecessary to understand this.

## Where shallow copying stops

Suppose each item becomes a team's list of scores. Copying the outer list retains references to those inner lists. Appending a team to the trial can then be independent, while appending a score to a shared team still changes data visible from the original.

We will solve nested copying in Advanced. This boundary prevents the mistaken assumption that `.copy()` always creates completely independent data.

Before modifying a collection, ask whether the official version and the trial should observe each other's changes. That requirement determines whether sharing or copying is appropriate.
