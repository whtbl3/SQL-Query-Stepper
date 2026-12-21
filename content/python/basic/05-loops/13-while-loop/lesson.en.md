---
schema_version: 1
title: "Looping on a Condition with while"
description: "Trace the condition, the changing value, and the stopping point."
---

# Looping on a condition with while

In the `for` lesson, you kept a running total and updated it after taking each item from a list. Keep that habit of tracking the value before and after each pass, but consider a different question. A packing desk has three orders left. It packs one order per pass. The controller only receives the number remaining, so it has to check that number to decide whether another pass should run.

The example starts with `remaining = 3`. Each pass prints the queue size **before** packing an order. When the queue is empty, it prints `finished` once. Predict what happens if the desk starts with an empty queue.

## The while condition

`remaining` is the **state** we carry between passes: it tells us how many orders still need packing. We can ask whether any work remains with `remaining > 0`. Try the check separately to see what it returns at the stopping point.

```python
print(3 > 0)
print(0 > 0)
```

```text
True
False
```

`while` uses the answer to decide whether to run the indented block below it. Python checks the condition **before the first pass**. When it reaches the end of the body, it goes back and checks again with the current value. The body therefore has two jobs in order: report the queue size, then reduce it by one to account for the work just done.

| Check | `remaining` at the start | `remaining > 0` | Printed in the body | `remaining` after the body |
| ---: | ---: | --- | ---: | ---: |
| 1 | 3 | `True` | 3 | 2 |
| 2 | 2 | `True` | 2 | 1 |
| 3 | 1 | `True` | 1 | 0 |
| 4 | 0 | `False` | — | — |

Read the third row, then the fourth. Zero appears **after** the last order is packed, so it is the input to the next check. The fourth check has no packing pass. Put `print("finished")` outside the body so it runs only after the loop ends.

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

With an input of 0, the first check fails and the body runs zero times, leaving only `finished`. With an input of 1, the body prints `1` once before `finished`. The same statements handle both cases.

## Off-by-one and progress toward the stop

Someone might write `>= 0` to allow zero as an input. Accepting a value as **input** and permitting **another packing pass** at that value are two decisions. Try the incorrect condition with an input of 1 to see where the extra pass comes from.

```python
remaining = 1
while remaining >= 0:
    print(remaining)
    remaining -= 1
print("finished")
```

```text
1
0
finished
```

After printing `1`, the state is correctly zero. The next check is wrong: `0 >= 0` is still true. With `remaining > 0`, the correct two lines are `1` and `finished`. If you use `remaining -= 2` with three orders while assuming each pass packs one, the program prints `3` then `1`, skipping `2`. The amount to subtract comes from the amount of work a pass does.

The body can also fail to move the condition toward the stop. Put the decrement outside the loop and the value stays at 3 after the first pass. The second check still sees 3 and the cycle continues. When reviewing the code, try tracing the first two rows of the table. If they begin with the same state and nothing outside the loop will change it, look for the update before running it.

The example assumes a nonnegative integer. When reading with `input()`, convert the string `"3"` with `int()` before the first check. Comparing `"3" > 0` raises `TypeError` in the condition itself, so conversion inside the body would come too late.

## Carry another value through each pass

The controller still gets three orders, but it can now pack **up to two** per pass. It must report how many passes it ran. We keep `remaining` to answer the stopping question and add `rounds` to count completed passes. If exactly one order remains, the last pass packs one. The `if` chooses the amount, then both paths reach the two updates in the same place.

| Before the pass | `packed` in the pass | `remaining` after the pass | `rounds` after the pass |
| ---: | ---: | ---: | ---: |
| 3 | 2 | 1 | 1 |
| 1 | 1 | 0 | 2 |

```python
remaining = 3
rounds = 0
while remaining > 0:
    if remaining >= 2:
        packed = 2
    else:
        packed = 1
    remaining -= packed
    rounds += 1
print(rounds, remaining)
```

```text
2 0
```

For four orders, trace the same two values and predict the answer before running the program. The counter `rounds` always increases by the same amount, while `remaining` can decrease by different amounts. A known number of passes fits a `for` loop; here the state after each pass determines when the loop is done.

In Practice, return to one order per pass, print the remaining count down to 1, then print `Go`. Check what your table predicts for input 0 before writing. The next lesson adds a decision this desk has not needed: even when the loop would continue, a value just read may tell it to skip this pass or stop immediately.
