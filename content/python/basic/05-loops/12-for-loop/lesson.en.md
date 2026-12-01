---
schema_version: 1
title: "Looping over a List with for"
description: "Visit items one at a time and compute a running total."
---

# Looping over a List with for

A list may contain many elements. Writing a separate statement for each one soon becomes awkward. A `for` loop tells Python to take each element in order and run the same block of code with it.

## Read a `for` loop

```python
colors = ["red", "blue", "green"]
for color in colors:
    print(color)
print("done")
```

```text
red
blue
green
done
```

On the first pass, `color` refers to `"red"`; then it refers to `"blue"` and `"green"`. The indented `print(color)` belongs to the loop and runs three times. `print("done")` is outside the loop, so it runs once after the loop finishes.

Now imagine `colors` is `[]`. There is no element to take, so the body does not run; `"done"` still prints. An empty list needs no special branch here.

## `for` receives elements from an iterable

In `for color in colors:`, Python requests the next element, binds `color` to it, and runs the indented block. It then requests another element. The loop ends when the source is exhausted. `color` is rebound on each pass; it is not a copy of the whole list. When you only need values, use `color` directly instead of calculating an index.

A list is not the only source. A string supplies characters, a tuple supplies elements, and `range(3)` supplies 0, 1, 2. In `range(1, 4)`, 4 is the excluded stop, so the values are 1, 2, 3. If you need both an index and a value, `enumerate(colors)` supplies a pair on each pass. When the task only needs values, `for color in colors` reads more clearly than creating indices and looking up `colors[index]`.

Changing the list being iterated can shift remaining elements and positions. For these early lessons, iterate over a stable list and put new results in another list when needed. This keeps the passes predictable.

## Carry a result across passes

Each pass can contribute to a shared result. Create a name before the loop and update it inside:

```python
scores = [4, 6, 3]
total = 0
for score in scores:
    total = total + score
print(total)
```

```text
13
```

After the first pass, `total` is 4; after the second it is 10; after the third it is 13. If `total = 0` were *inside* the loop, each pass would erase the previous result. The position of initialization determines whether the value really accumulates.

When you need a sequence of integers, `range()` provides an iterable. `range(3)` yields 0, 1, and 2; 3 is the stopping point, not the final element. For a dict, `items()` yields key–value pairs so that a loop can read both parts. The idea remains the same: `for` requests the next element until the source is exhausted.

To check the addition, trace `total` after each pass: 4, 10, and 13. After the second pass, it must equal the sum of the two elements read so far. If it has returned to 6, you may have put `total = 0` inside the loop. This is a small invariant: after each pass, the accumulator equals the sum of the input already processed.

Give the trace one row per element actually yielded by `for`. If your table has more rows than the list, you may have counted the final exhaustion check as another pass. It does not run the body or add a number.

**Check.** With `scores = []` and `total = 0`, the final result is 0 because the body has zero passes. Place `print(total)` inside the block for `[4, 6, 3]` and it prints 4, 10, 13 on separate lines; outside, it prints only 13. The addition is the same, but display happens at a different time. For finding a maximum, initializing to `0` is unsafe with all-negative input; choose an initial value that fits the task and its empty-list rule.
## Three mistakes when tracing a for loop

**Putting an accumulator in the wrong place.** Resetting it on every iteration discards the total:

```python
scores = [4, 6, 3]
for score in scores:
    total = 0
    total = total + score
print(total)
```

```text
3
```

Move `total = 0` **before** the `for`. In the wrong version, after the last iteration `total` is only the last score, `3`. A per-iteration table of `total` reveals the mistake immediately.

**Including the stop value of `range`.** The stop is not produced:

```python
for number in range(3):
    print(number)
```

```text
0
1
2
```

To print `3` as well, use `range(4)` or `range(0, 4)`. `range(3)` produces three values starting at zero, not every value from zero through three. List the actual values rather than guessing from the argument name.

**Using an index beyond a list.** Iterating over the list itself avoids this boundary error:

```python
colors = ["red", "blue"]
for index in range(len(colors) + 1):
    print(colors[index])
```

```text
red
blue
IndexError: list index out of range
```

Use `for color in colors: print(color)` if you need only elements. If you need indices, `enumerate(colors)` supplies valid indices with values. `range(len(colors))` also stays in bounds but is longer when the index is unnecessary.

## Edge cases

An empty list makes the `for` body run zero times; an accumulator initialized before the loop keeps its starting value. `range(0)` is empty too. A `for` can visit the characters of a string, but it does not change the string itself. Save or combine results if new output is needed. Avoid adding or removing elements from the list being visited while learning to trace iterations, since the source changes during the loop.

## Summary

- `for` takes each element from an iterable and runs the indented body.
- A line outside the body runs after the loop, even for empty input.
- Initialize an accumulator before the loop to preserve results across iterations.
- A `range` stop value is excluded.
- Iterate over elements when you do not need indices; use `enumerate` when you need both.

In the price total, reaching the end of the list also finishes the work. If a packing desk only supplies a count of what remains, we still update state after each pass, but we must decide whether to start another pass ourselves. The while lesson begins with that decision.
