---
schema_version: 1
title: "Branching with if, elif, and else"
description: "Select exactly one branch and order thresholds correctly."
---

# Branching with if, elif, and else

A comparison produces a Boolean value; **branching** uses it to decide which block of code runs. `if` checks the first condition. `elif` is checked if earlier branches were not selected. `else` handles what remains. The code belonging to a branch is **indented** beneath it.

```python
score = 15
if score >= 20:
    label = "gold"
elif score >= 15:
    label = "silver"
else:
    label = "practice"
print(label)
```

```text
silver
```

Python checks from top to bottom. With `score = 15`, the first condition is false and the second is true. Python runs the `silver` branch and skips `else`.

## A branch chain chooses at most one path

Python checks `if` first. Only when it is false does it consider the following `elif`. Once one branch is true, Python executes its body and leaves the whole `if`/`elif`/`else` chain. The example therefore assigns one label. `else` has no condition of its own; it accepts everything that the earlier branches did not.

Two separate `if` statements behave differently. Each checks its own condition, so both bodies may run. Use `elif` when you intend to choose one of several mutually exclusive labels. Use separate `if` statements when two actions may both be required. The structure tells you whether Python keeps checking after the first true condition.

## Branch order matters

If you put `score >= 15` before `score >= 20`, a score of `25` would stop at the first branch and never reach `gold`. Both conditions are true for `25`, but an `if`/`elif` chain selects only the **first** true branch.

Try values at the boundaries: `14`, `15`, `19`, and `20`. Each checks a different part of the logic. The practice task uses these three labels. Before coding, read its requirements in the priority order of your branches. Use `else` when nothing else needs to be tested, rather than writing another long comparison for all remaining cases.

## Indentation is syntax

The colon begins a block, and indented lines belong to that block. Reducing the indentation to the level of `if` leaves it. A `print(label)` outside the chain runs after a branch is selected; inside one branch, it runs only when that branch is chosen. Python does not use braces for blocks, so consistent indentation matters. If output appears more or less often than expected, inspect the location of `print()`.

A condition need not be a comparison. Python applies truthiness rules: `0`, `""`, `[]`, `{}`, and `None` count as false in `if`; nonzero numbers and nonempty collections generally count as true. Thus `if items:` can ask whether a list has elements. When `0` and `None` must mean different things, use an explicit comparison; truthiness alone sends both down the same path.

## Check order and coverage

For thresholds 20 and 15, make a table for 14, 15, 19, 20, and 25. Record whether the first condition is true, and whether the second is reached. At 25, the first condition wins even though `25 >= 15` is also true. At 14, neither branch before `else` matches. This small table checks both priority and coverage.

When adding a case, ask whether a broader earlier condition captures it. Ordering from narrow to broad is a common approach, but examine the actual rules of the task. One plausible example output does not establish that every branch is correct.
## Variation: test both thresholds

Replace one score with values around the boundaries. A small function applies one rule to each case:

```python
def label(score):
    if score >= 20:
        return "gold"
    elif score >= 15:
        return "silver"
    else:
        return "practice"

for score in [14, 15, 19, 20]:
    print(score, label(score))
```

```text
14 practice
15 silver
19 silver
20 gold
```

`14` passes no condition; `15` and `19` use the second branch; `20` is taken by the first. `return` ends the function, just as a true branch causes Python to skip the remaining `elif` and `else` branches of that chain.

## Three control flow mistakes

**Putting the broad threshold first.** The code runs, but the first branch captures `25`:

```python
score = 25
if score >= 15:
    label = "silver"
elif score >= 20:
    label = "gold"
print(label)
```

```text
silver
```

Put `score >= 20` first. In an `if`/`elif` chain, Python stops at the first true branch. It does not choose the most specific condition for you.

**Writing two `if` statements when only one label is wanted.** Independent `if` statements can both run:

```python
score = 25
if score >= 15:
    print("silver")
if score >= 20:
    print("gold")
```

```text
silver
gold
```

If the actions exclude each other, use `elif` for the second and put the high threshold first. If both messages are intended, two `if` statements are correct. Choose according to the contract.

**Leaving a value undefined on one path.** Without `else`, a low score may leave a name missing:

```python
score = 10
if score >= 20:
    label = "gold"
elif score >= 15:
    label = "silver"
print(label)
```

```text
NameError: name 'label' is not defined
```

Add `else: label = "practice"` or set a default before the branch chain. Trace the path where no condition is true, not just the example that passes a threshold.

## Edge cases

An empty list, empty string, `0`, and `None` are all false in a condition, but they do not mean the same thing. If zero is a valid score while `None` means missing, use `score is None` to distinguish them. Indentation determines which lines belong to a branch; a `print` after dedenting runs after the branch chain. `else` has no condition of its own and runs only when every earlier branch is false.

## Summary

- An `if`/`elif`/`else` chain selects at most one branch.
- Python tests from top to bottom; the first true branch wins.
- Two independent `if` statements can both run.
- The colon and indentation define a branch body.
- Test boundaries and the path with no true branch to avoid missing values.

The next lesson joins conditions with `and`, `or`, and `not`.
