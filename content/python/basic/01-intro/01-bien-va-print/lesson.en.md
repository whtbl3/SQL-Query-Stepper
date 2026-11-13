---
schema_version: 1
title: "Names, Values, and Objects"
description: "Explain assignment and trace two names that refer to the same number."
---

# Names, Values, and Objects

## Keeping a value for later use

The introduction showed Python displaying a greeting. A program also needs to reuse information. A score appears on screen, participates in the next calculation, and gets compared with the updated score. Repeating the literal 10 everywhere would require changing every occurrence whenever the score changes.

We need a name for the data. `score = 10` binds the name `score` to an integer object whose value is 10. When an expression uses that name, Python looks up the object it currently refers to. This is the role of a **variable** here. Its name describes what the data means in the program.

The `=` sign performs assignment. Python evaluates the right side, then binds the name on the left to the result. Thus `score = score + 5` is not an equation asserting that both sides are equal. It asks Python to read the current score, add five, and update the binding.

## Value, type, and identity

For the number 10, the **value** is 10 and the **type** is `int`, meaning integer. **Identity** distinguishes this particular object from other objects. `type(score)` reports its type; `id(score)` returns an integer representing its identity during the current execution. That integer is not a persistent customer or record identifier.

Think of a variable name as a label pointing to data. Two labels can point to one object. Moving one label to a different object does not move the other label with it.

```text
After previous_score = score     After score = score + 5
previous_score ─┐                previous_score ──▶ [10]
               ├──▶ [10]
score ─────────┘                score ───────────▶ [15]
```

## Follow one execution

```python
score = 10
previous_score = score
score = score + 5
print("Before:", previous_score)
print("After:", score)
```

```text
Before: 10
After: 15
```

Read the second assignment at the moment it runs. The name on the right refers to 10. The new name refers to 10 as well. The addition produces 15 and only score is rebound.

## Two names for the initial score

Assignment happens when execution reaches the statement. This smaller example separates rebinding from arithmetic: both names initially refer to 10, and the final assignment changes only `score`.

```python
score = 10
saved = score
score = 20
print(score)
print(saved)
```

```text
20
10
```

The outputs 20 and 10 show that `saved` is not a shortcut that re-reads `score`. It retains its own binding. Later we distinguish rebinding a name from modifying an object shared by several names.

## Following each assignment

The first line binds `score` to 10. The second reads that binding and adds `previous_score` as another name for the same object. On the third line, Python evaluates the addition first. Its result is 15, so `score` is rebound to that result. Integers cannot be modified in place; the program does not turn the object 10 into 15.

The two `print` calls reveal the two values. `"Before:"` and `"After:"` are display labels. Commas separate arguments to `print`, which inserts a space between them by default.

Assignment does not create a formula that keeps recalculating. If `score` changes again, `previous_score` keeps its old binding until that name is reassigned.

## Choosing readable names

`score` explains the purpose of the data. A name such as `x` would work, but readers would have to infer its meaning. Lowercase words separated by underscores, such as `previous_score`, are conventional. Names are case-sensitive, so `score` and `Score` are different names.

Python does not require a type declaration before this assignment. Nevertheless, every data object has a type, and operations must suit that type. Numbers and strings will make this distinction concrete. First, the next lesson puts this code in a file and runs it.
