---
schema_version: 1
title: "Stopping or Skipping a Loop Pass"
description: "Use break and continue according to the input rules."
---

# Stopping or Skipping a Loop Pass

## Some items need different treatment

Adding every item works only when every item belongs in the result. A source may contain markers meaning “ignore this record” or “the relevant data has ended.” Those messages have different consequences.

This example defines negative numbers as invalid and zero as an end marker. That is an application rule, not a built-in meaning of those numbers in Python.

`continue` skips the rest of the current pass. `break` leaves the nearest loop.

```text
Read score
   ├─ zero ───────▶ leave loop
   ├─ negative ───▶ skip this pass, get next item
   └─ otherwise ──▶ add to total, get next item
```

Checks come before addition so rejected items never enter the total. After either control statement, the remaining body statements for that pass do not execute.

## Follow one execution

```python
total = 0
for score in [2, -1, 4, 0, 9]:
    if score == 0:
        break
    if score < 0:
        continue
    total += score
print(total)
```

```text
6
```

Walk through the sequence in order. Add 2. At -1, continue skips the addition. Add 4. At zero, break moves execution past the loop.

## Code after a broken loop still runs

`break` leaves the nearest loop rather than the entire program. This small search shows where traversal stops and where execution resumes.

```python
for code in ["A", "B", "C"]:
    print("checking", code)
    if code == "B":
        break
print("finished")
```

```text
checking A
checking B
finished
```

A and B are checked, C is skipped, and `finished` still prints. A message specifically for an unsuccessful search needs a recorded result or the loop's `else`, rather than unconditional placement here.

## Follow one traversal

The initial 2 makes the total 2. At -1, addition is skipped but traversal continues. The next item, 4, brings the total to 6. Zero triggers `break`, so 9 is never processed.

Using `continue` for zero would allow 9 into the sum. Using `break` for negatives would stop before 4. The final answer reveals an error, while tracing the items explains it.

## Longer-program pitfalls

In a `while` loop, `continue` returns to the condition check. If the state update occurs afterward, that pass skips it and may loop forever. Consider both skipped work and progress toward the next state.

Inside nested loops, `break` exits only the nearest enclosing loop. It does not stop every loop or the whole program. A function can use `return` to leave the function, which comes next.

Python also supports `else` after a loop. It runs when the loop ends normally without `break`, which can express an unsuccessful search. It is not required for our first project, but recognize that it concerns loop completion rather than an inner `if` condition.
