---
schema_version: 1
title: "Looping on a Condition with while"
description: "Trace the condition, the changing value, and the stopping point."
---

# Looping on a Condition with while

A `for` loop fits when there is a source of elements to traverse. A `while` loop repeats **while a condition remains true**. To read it, first find the condition and the statement that can change it.

## Follow the condition

```python
remaining = 3
while remaining > 0:
    print(remaining)
    remaining = remaining - 1
print("finished")
```

```text
3
2
1
finished
```

Python checks `remaining > 0` before every pass. With 3, the condition is true and the body runs. After subtraction, the value is 2 and Python checks again. Once `remaining` reaches 0, the condition is false; the body does not run again, and execution continues with `print("finished")`.

The first check may already be false. If `remaining` starts at 0, the program prints only `"finished"`. A `while` loop does not promise to run its body even once.

## The condition is reevaluated

`while remaining > 0:` does not fix a number of passes in advance. Before every pass, Python evaluates the expression using current state. If the first check is false, the body does not run. A statement in the body is not guaranteed even one execution.

Make three columns: value before a check, condition result, and value after the body. Starting at 3 gives 3 true then 2, 2 true then 1, 1 true then 0, and finally 0 false with no body result. There are four condition checks and only three passes. Counting them separately clarifies when the line after the loop is reached.

## What makes it stop?

In the example, `remaining = remaining - 1` moves the condition toward `False`. Remove that line and `remaining` stays 3: the loop prints 3 indefinitely and never reaches the final statement. When reading a `while` loop, identify **which state changes on each pass** and **which value will make the condition false**.

Not every `while` loop counts down. Its condition may depend on input or another operation. The reading pattern is still the same: check, run the body if true, update state, then check again. The next lesson introduces two ways to direct a loop from inside its body.

A finite `while` loop needs progress: some change must eventually make its condition false. Place the decrement outside the block by mistake and the loop keeps seeing the same value 3. Decrement twice per pass and you may skip a value you intended to process. Before execution, identify the state that changes, its direction, and the stopping value. If state comes from outside input, consider an input that never meets the stopping condition.

The boundary determines the number of passes. Starting at 3 and subtracting 1 each time, `remaining > 0` prints 3, 2, 1; `remaining >= 0` prints 0 as well and stops at -1. The `=` adds a pass. **Check:** starting at 0 with `> 0` gives zero passes because the first check is false. Starting at 1 gives one pass, printing 1 before decreasing to 0. Starting at -1 also gives zero passes. Each answer follows from checking before the body.

When a condition depends on several names, check progress on every path. If `remaining` decreases only in one branch and another branch leaves it unchanged, the loop may get stuck there. A table of state before and after each pass reveals the first pass without progress. If a loop intentionally waits for outside input, state which event can change its condition so the waiting behavior is clear.
## Variation: the condition is false at the start

`while` tests before running the body; it does not promise even one iteration:

```python
remaining = 0
while remaining > 0:
    print(remaining)
    remaining -= 1
print("finished")
```

```text
finished
```

At `0`, Python skips the entire block and goes to the final line. If a program must do one step before deciding whether to repeat, put that step before `while` or design the condition accordingly.

## Three stopping mistakes

**Using `>=` instead of `>`.** One `=` adds another iteration:

```python
remaining = 2
while remaining >= 0:
    print(remaining)
    remaining -= 1
```

```text
2
1
0
```

If only positive values should be processed, use `remaining > 0`. Test the exact boundary `0`: it belongs to the wrong version's last iteration but not the intended one.

**Updating state too much in one iteration.** The loop stops but skips a value:

```python
remaining = 3
while remaining > 0:
    print(remaining)
    remaining -= 2
```

```text
3
1
```

To visit `3`, `2`, and `1`, use `remaining -= 1`. A before-and-after state table exposes the skipped `2`. Updating in the wrong direction is worse: state may move away from the stopping point and never finish.

**Using input text as a number.** Comparison with an integer does not convert a string automatically:

```python
remaining = "3"
while remaining > 0:
    remaining -= 1
```

```text
TypeError: '>' not supported between instances of 'str' and 'int'
```

Convert with `int(remaining)` before entering the loop and handle nonnumeric input if needed. Do not place conversion too late inside the body: the condition is tested **before** the first iteration.

## A variation with more than one state value

If a condition depends on two names, every continuing path must make progress toward a stopping condition. For example, a loop checking both `remaining > 0` and `enabled` stops when either becomes false. Before running it, write down the initial values, values after each body run, and the condition at the next check. An update after `continue` can be skipped, leaving the same state forever; the next lesson examines that directly.

## Summary

- `while` tests its condition before **every** iteration, including the first.
- State must move toward a value that makes the condition false for a finite loop.
- `>` and `>=` differ at the zero boundary.
- Track state before and after each iteration to catch skips or endless repetition.
- Convert input text to a number before using it in a numeric condition.

The next lesson gives you `break` and `continue` to exit a loop or skip the rest of one iteration.
