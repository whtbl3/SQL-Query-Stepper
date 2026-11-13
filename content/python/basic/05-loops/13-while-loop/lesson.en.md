---
schema_version: 1
title: "Looping on a Condition with while"
description: "Trace the condition, the changing value, and the stopping point."
---

# Looping on a Condition with while

## The number of passes can depend on state

With `for`, the source determines whether another item exists. Other jobs depend on changing state: a countdown continues while time remains, or an interactive program runs until the user exits.

`while remaining > 0:` tests a condition before every pass. After the body, execution returns to that test. It does not automatically advance to another list item.

```text
remaining = 3
      ↓
remaining > 0? ── no ──▶ print Go, finish
      │ yes
      ▼
print remaining
      ↓
decrease remaining by 1
      └──────────▶ test again
```

Read three parts together: the initial state, the continuation condition, and the update. Missing one can prevent execution or cause an endless loop. For this integer, `remaining -= 1` means `remaining = remaining - 1`.

This is a numerical countdown, not a real clock. It prints each number immediately; no one-second wait has been requested.

## Follow one execution

```python
remaining = 3
while remaining > 0:
    print(remaining)
    remaining -= 1
print("Go")
```

```text
3
2
1
Go
```

Follow the final pass. Python sees that 1 is above zero, prints 1, and reduces the count to zero. It checks again at the top. Only after that false check does it reach the line printing Go.

## The condition is checked before the first pass

An initial zero reveals that `while` does not mean “perform once, then decide.” Statements after the loop can run even when its body never does.

```python
remaining = 0
while remaining > 0:
    print("inside", remaining)
    remaining -= 1
print("outside", remaining)
```

```text
outside 0
```

No line begins with `inside`. That follows the written condition. When a loop appears inactive, inspect its initial state and condition before searching its body for a defect.

## The final check matters

At 1, the condition succeeds, the program prints 1, and the update makes the value 0. Another check fails before `print("Go")` runs. Starting at 3 therefore causes three body executions but four condition checks.

Starting at zero causes no body executions. `while` does not guarantee one pass, so avoid relying afterward on a name created only inside a possibly skipped loop.

## A loop does not decide its own stopping rule

Remove the decrement and `remaining` stays 3 forever. Ctrl+C can interrupt such a terminal program, but fixing it requires identifying the state that should have changed.

State can also change through fresh input. A command-reading loop must read another command during each pass; reading only before the loop gives the user no opportunity to change it.

A countdown could also use `for` with `range`. Here `while` exposes condition-driven repetition. Choose based on what controls continuation. Next we will stop a loop early or skip an individual pass.
