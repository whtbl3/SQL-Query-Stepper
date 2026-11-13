---
schema_version: 1
title: "Parameters and return"
description: "Write a function that takes inputs and returns a result to its caller."
---

# Parameters and return

## One calculation used in several places

Copying a scoring rule into both a display and a report is initially convenient. When the rule changes, every copy needs updating. A missed copy can make parts of one program disagree.

A **function** gives a name to code that receives data and returns a result. Callers of `award` supply a score and bonus while the rule stays in one place.

```text
Caller supplies 10 and 5
          ↓
award(score, bonus)
          ↓ compute score + bonus
return sends 15 to the caller
          ↓
Caller may print it or use it again
```

`def` defines the function. Names in its parentheses are **parameters**; supplied values such as 10 and 5 are **arguments**. The indented body executes when called, not simply when Python encounters the definition.

In `print(award(10, 5))`, Python first obtains the inner call's result, then passes 15 to `print`. Reading from the inner expression outward reveals the data flow.

## Follow one execution

```python
def award(score, bonus):
    return score + bonus

print(award(10, 5))
```

```text
15
```

In award(10, 5), 10 binds to score and 5 binds to bonus. The return line computes 15 and sends it out. The surrounding print call displays it.

## Visible output is not a returned value

Both functions concern 10 plus 5, but their result interfaces differ. Printing the caller's received value separates display from return behavior.

```python
def show_total(a, b):
    print(a + b)

def get_total(a, b):
    return a + b

shown = show_total(10, 5)
received = get_total(10, 5)
print("shown result:", shown)
print("received result:", received)
```

```text
15
shown result: None
received result: 15
```

The first 15 is printed inside `show_total`, but `shown` receives `None`. `get_total` displays nothing itself and returns 15 into `received`. Returning calculations leaves their use to the caller.

## Return versus print

`print` displays information. `return` ends the current call and hands a value to its caller. A function that merely prints 15 does not give the caller that number to reuse. Reaching the end without returning a value produces `None`.

`new_score = award(10, 5)` saves the result without displaying anything. It can later be printed, compared, or passed to another function. Separating calculation from presentation makes the function reusable.

`return` stops the remaining body for that call. Placing it too early in an accumulation loop can return after just one item. Indentation still determines the behavior.

## A small interface and a clear responsibility

Parameter names need not match caller names. `award(current, 5)` passes the value referenced by `current` into `score`. Rebinding this integer parameter does not rebind the caller's `current`.

A useful function has a purpose you can describe in one sentence. `award` calculates a new score; it need not also read the keyboard, write files, and send notifications. This separation lets us check it using small inputs in the next lesson.
