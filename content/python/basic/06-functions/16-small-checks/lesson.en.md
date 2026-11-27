---
schema_version: 1
title: "Checking a Function with Small Examples"
description: "Choose hand-checkable cases and look up a function's documentation."
---

# Checking a Function with Small Examples

A function can finish without an error and still return the wrong result. To check it, choose input for which you **know the correct output**, call the function, and compare. Small cases let you follow each change of state.

## Do not test only the comfortable case

Suppose a function must add the numbers in a list:

```python
def total(values):
    result = 0
    for value in values:
        result = result + value
    return result

print(total([3, 4]))
print(total([]))
print(total([-2, 5]))
```

```text
7
0
3
```

These calls check different things. `[3, 4]` checks addition across multiple elements. `[]` checks the initial value: the `for` loop does not run, so the function returns `result` immediately after initialization. `[-2, 5]` checks that the function does not accidentally assume every number is positive.

If `result` started at 1, the empty-list call would reveal the error at once. With a long list, an error of one can be harder to trace. A boundary case is not a decorative extra; it is often the shortest way to see whether the algorithm is correct from the beginning.

## Expected values must be independent

Before calling a function, calculate expected output from the task's rule. Copying actual output into an “expected” column merely confirms that code repeats itself, even if it is wrong. For `total([3, 4])`, expected 7 comes from calculating 3 + 4 by hand. For `total([])`, expected 0 follows from the meaning of a sum with no elements and the initial value, not from seeing the program print 0.

Give each case a reason. A typical case exercises the main path, an empty case checks zero passes, and a negative case challenges an easy assumption. For a threshold, try just below, exactly at, and just above it to distinguish `>` from `>=`. Ten similar inputs often tell you less than three inputs that follow different branches.

Record a prediction with `assert total([3, 4]) == 7`. If the comparison is true, execution continues without output. If false, Python raises `AssertionError`. This is a short check while learning; later a test framework can organize many such checks. The principle remains a clear input with an expected output determined before running the code.

## When the result is wrong, follow the state

Do not change code by guessing. With a short input, record `result` before and after each pass. Find the first point where it differs from the expected value. Only then inspect the relevant update or condition. Later we can turn these calls into automated tests; for now, build the habit of making a **specific prediction** before running a function.

The Basic project combines functions, loops, and conditions. Bring this checking method with you: try an ordinary input, a boundary input, and an empty input when the function can accept one.

When a check fails, do not immediately change the expected value to match actual output. Revisit the rule, calculate by hand, and trace state before and after each pass. For `total([-2, 5])`, `result` goes from 0 to -2 to 3. A result of 5 may mean the negative number was skipped; a result of 4 may mean the initial value was wrong. The difference suggests where to look but does not prove a cause.

Check the return value separately from display. A function may return the right number while the script formats it incorrectly. Conversely, a function that prints a beautiful line may still return `None`. The next project requires both correct calculation and correct output lines.

**Check:** if `total([])` returns 1, the empty case exposes an error because no addition happened; look at initialization or return. If `assert total([3, 4]) == 7` runs without output, that is normal when its comparison is true. A result of 3 for `total([-2, 5])` confirms this negative case, not every list of negative values.
## Variation: put expected values in code with assert

A successful `assert` prints nothing. Add a final line to show that all three checks completed:

```python
def total(values):
    result = 0
    for value in values:
        result += value
    return result

assert total([3, 4]) == 7
assert total([]) == 0
assert total([-2, 5]) == 3
print("checks passed")
```

```text
checks passed
```

Calculate expected values from the addition rule rather than copying output you just observed. For each new case, choose a different path: empty input, a negative number, or several elements.

## Three easy testing mistakes

**Not testing empty input.** A function with a wrong initial value may look nearly correct on ordinary input:

```python
def total(values):
    result = 1
    for value in values:
        result += value
    return result

print(total([3, 4]))
print(total([]))
```

```text
8
1
```

Both results are off by one; the empty case points directly at `result = 1` because the loop has not run. Initialize with `0`, then rerun both ordinary and empty cases.

**Writing the wrong expected value and trusting actual output.** A failed `assert` is a reason to check both code and expectation:

```python
def double(value):
    return value * 2

assert double(4) == 9
```

```text
AssertionError
```

Under the definition, the correct expected value is `8`, so use `== 8`; do not change the function just to satisfy an incorrect test. If a requirement says otherwise, reread it before deciding which side needs repair.

**Testing only the middle and missing the boundary.** For “at least 15,” these cases distinguish `>` from `>=`:

```python
def eligible(score):
    return score >= 15

for score in [14, 15, 16]:
    print(score, eligible(score))
```

```text
14 False
15 True
16 True
```

If you accidentally write `score > 15`, cases 14 and 16 still look right; only 15 catches it. Each case should have a reason to exist, not merely increase the test count.

## Edge cases

An `assert` is skipped if Python runs with optimization `-O`, so it suits tests and development checks rather than required validation of program input. One passing case does not prove all inputs work; it supplies evidence for that case. With multiple branches, choose a case for each branch and values near the boundaries. When actual and expected differ, trace state before and after each iteration to find the first divergence.

## Summary

- Calculate expected values independently before running the function.
- Choose ordinary, empty, and boundary cases from the function's rule.
- A passing `assert` is silent; a failing one raises `AssertionError`.
- A failed test requires checking both code and expected value.
- Use a small state table to find the first iteration that diverges.

The next project combines functions, loops, and conditions in a report with a clear input/output contract.
