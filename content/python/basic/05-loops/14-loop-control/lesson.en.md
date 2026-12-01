---
schema_version: 1
title: "Stopping or Skipping a Loop Pass"
description: "Use break and continue according to the input rules."
---

# Stopping or Skipping a Loop Pass

In the while lesson, the packing desk stopped when no orders remained. Here the desk receives a list of scanner codes. Some codes mark a pass to skip, and STOP marks the end of the session. The list can still contain codes after STOP. Python uses `continue` to end one pass and `break` to leave the entire loop as soon as that code is read.

## Two different paths

Read the two marker rows in the trace before looking at the printed result. Both bypass `print(code)` on the current pass, but the last column shows that only one returns to the list.

| Scanner code | Action this pass | Where execution goes next |
| --- | --- | --- |
| A | Print A | Read SKIP |
| SKIP | Run continue | Read B |
| B | Print B | Read STOP |
| STOP | Run break | Print done after the loop |
| C | Never read | — |

```python
codes = ["A", "SKIP", "B", "STOP", "C"]
for code in codes:
    if code == "SKIP":
        continue
    if code == "STOP":
        break
    print(code)
print("done")
```

```text
A
B
done
```

For `"SKIP"`, `continue` ends the **current pass**. Python goes back for the next element, so `print(code)` does not run for `"SKIP"`. For `"STOP"`, `break` leaves the **whole loop**. Element `"C"` is never examined. `print("done")` is outside the loop and still runs after `break`.

Imagine replacing `break` with `continue` in the `"STOP"` branch. The loop would then reach `"C"` and print another line. One keyword changes whether later elements are read.

## Placement within the body

`continue` and `break` affect only code that has not yet run. Statements before them on the same pass have already taken effect. If you add a number to `total` and then reach `continue`, the addition is not undone. If `continue` comes before the addition, that number does not contribute. Read the body from top to bottom rather than finding the keywords and guessing their general effect.

In nested loops, these keywords affect the nearest enclosing loop. A `break` inside the inner loop leaves that loop; the outer loop may continue its own pass. Mark the indentation level to which control returns. This lesson uses one level so the rule is clear before deeper structures.

## Trace each pass

With several branches, do not guess the output by looking only at the `print` statements. For each element, record its value, which branch is true, whether `continue` or `break` runs, and where execution goes next. This also exposes an update placed after `continue`: that update is skipped on such a pass. In a `while` loop, skipping the update can prevent its condition from ever changing.

Use `break` when the loop has a reason to finish; use `continue` when only the current element needs no further processing. Read code after the loop separately.

`break` expresses a stopping rule: a target was found or an end marker appeared. `continue` expresses a skip rule: ignore this element, but keep iterating. With `while`, check whether `continue` skips a state update. If the condition uses `index` but a skip branch never increments it, the loop can revisit the same element forever. Ensure every continuing path makes progress.

**Check:** if `"STOP"` is the first `codes` element, nothing prints inside the loop but `"done"` still prints because it is outside. An empty list also prints only `"done"`, this time because no pass occurred rather than because of `break`. Replacing the example's `break` with `continue` allows `"C"` to print before `"done"`; only the `"STOP"` pass was skipped. Similar output can have different causes, so trace control flow.

A three-column table can record the current marker, branch action, and whether another element is read. For `"STOP"`, the last answer is “no”; for `"SKIP"`, it is “yes.” The table also reveals a `continue` placed too early: if the `total` update comes later, the skipped element is not added. Decide whether skipping should happen before or after addition according to the data rule. A brief comment can describe a marker, but statement order and test cases still establish the loop's actual behavior.
## Variation: an empty loop source

With empty input, neither `break` nor `continue` can run, but code after the loop still does:

```python
codes = []
for code in codes:
    if code == "STOP":
        break
    print(code)
print("done")
```

```text
done
```

This output matches a case with `STOP` first, but the path differs. With an empty list, the body never starts. With `STOP` first, it starts and then immediately breaks. Do not infer the whole control flow from final output alone.

## Three wrong control choices

**Using `break` when only one element should be skipped.** At `SKIP`, the whole loop ends, so `B` is never read:

```python
for code in ["A", "SKIP", "B"]:
    if code == "SKIP":
        break
    print(code)
```

```text
A
```

Use `continue` to skip the rest of the `SKIP` iteration while still reaching `B`. Choose by whether later elements still need consideration.

**Putting `continue` before an addition you need.** Statements after `continue` do not run on that iteration:

```python
total = 0
for score in [5, 0, 3]:
    if score == 5:
        continue
    total += score
print(total)
```

```text
3
```

If `5` should still contribute to the total but some other work is skipped, move `total += score` before the `continue` branch. If score `5` really should be excluded, the current code is fine. Read the requirement before changing it.

**Assuming `break` exits all nested loops.** It exits only the nearest loop:

```python
for group in ["A", "B"]:
    for code in ["STOP", "X"]:
        if code == "STOP":
            break
        print(code)
    print("group", group)
```

```text
group A
group B
```

The inner loop ends in each group, while the outer loop moves to the next group. To stop both, design a flag or move the logic into a function and `return`. A single `break` does not jump across two indentation levels.

## Edge cases

In a `while`, `continue` returns to the condition immediately. If the state update is after it, state may remain unchanged and the loop can run forever. Ensure every continuing path makes progress or update state before the skip check. `break` still allows code **after** the loop to run unless a separate `return` or exception intervenes. In an empty loop, neither keyword is executed.

## Summary

- `break` exits the nearest loop; `continue` skips the rest of one iteration.
- Code after a loop can still run following `break`.
- Statements before a keyword have taken effect; those after `continue` are skipped.
- In `while`, place updates so every continuing path moves toward a stop.
- Trace each element and indentation level in nested loops.

The next lesson puts repeated logic in a function so you can call it with different input without copying code.
