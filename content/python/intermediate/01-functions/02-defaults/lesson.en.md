---
schema_version: 1
title: "Keyword Arguments and Defaults"
description: "Use None to create a fresh list per call."
---

# Keyword Arguments and Defaults

A page greets many people. Most greetings end in `!`, while a few need `.`. Requiring every call to pass both the name and punctuation repeats the same choice across callers. More dangerously, if a function silently retains a shared list between calls, one person's data can appear in the next person's result. A default value solves the first problem, but you must understand when it is created to avoid the second.

When you call a function, Python matches each **argument** with a **parameter**. Arguments can be passed by position or by name. A parameter with a **default value** may be omitted from a call; Python uses the default when no matching argument is supplied.

## A model for binding arguments

Think of a signature as a list of places waiting for values. Python fills positional arguments from left to right and keyword arguments by name. An unfilled place with a default receives that default; a required place left empty makes the call fail before the function body executes.

```text
greeting("Leo", punctuation=".")
           │               │
           ▼               ▼
        name="Leo"   punctuation="."
```

In `def greeting(name, punctuation="!"):`, `name` is required and `punctuation` has a default. In `greeting("Leo", punctuation=".")`, the first string enters `name` by position and the second enters `punctuation` by name. You may omit the second argument to use `!`. You cannot fill `name` by position and then fill it again by keyword.

A call can pass keyword arguments in a different order from the signature, provided each parameter receives one value. Ordinary positional arguments must precede keyword arguments in call syntax. If a call raises `TypeError`, check argument binding before looking for a bug in the function body. Python has not entered the body if it cannot bind all required parameters.

```python
def greeting(name, punctuation="!"):
    return f"Hello, {name}{punctuation}"

print(greeting("Maya"))
print(greeting("Leo", punctuation="."))
```

```text
Hello, Maya!
Hello, Leo.
```

In the first call, `name` receives `"Maya"` by position while `punctuation` uses `"!"`. The second call supplies `punctuation` by name and replaces the default with `"."`. Keyword arguments clarify choices, especially when several parameters have the same type.

| Call | `name` | `punctuation` | Result |
| --- | --- | --- | --- |
| `greeting("Maya")` | `"Maya"` | default `"!"` | `"Hello, Maya!"` |
| `greeting("Leo", punctuation=".")` | `"Leo"` | `"."` | `"Hello, Leo."` |
| `greeting("Ava", "?")` | `"Ava"` | `"?"` | `"Hello, Ava?"` |

The third row is a valid variation: both arguments are positional. It works, but `punctuation="?"` usually makes the intent clearer. Replace `"Ava"` with an empty string and the function still returns `"Hello, !"`; Python does not decide on its own whether a name is meaningful. If empty names must be rejected, write that rule in the function.

## A mutable default can survive several calls

Python creates a default when it **defines** the function, not for every call. This rarely surprises us with immutable numbers or strings. With a mutable list, two calls can modify the same object:

```python
def collect(item, items=None):
    if items is None:
        items = []
    items.append(item)
    return items

print(collect("red"))
print(collect("blue"))
```

```text
['red']
['blue']
```

`None` signals that the caller supplied no list. Each such call creates a fresh list in the function body. If `items=[]` were written in the parameter list, the second call would see the list changed by the first.

Follow `collect("red")` step by step: `item` receives `"red"`, `items` receives the default `None`, `items is None` is true, and `items = []` creates a new list before `append`. When the call ends, its local name `items` stops being used, though a caller can retain the returned list. In `collect("blue")`, the function receives `None` again and creates a different list. That is why the two printed lines do not accumulate items.

Another variation passes an existing list: `shared = []; collect("green", shared)` returns `["green"]` and also changes `shared` to `["green"]`. The function modifies an object supplied by the caller. If its contract says to preserve that list, it must copy the list before appending. A default of `None` only prevents a *default list* from being shared; it does not automatically make the function free of side effects.

When reading a signature, check which parameters are required, which have defaults, and whether a default is mutable. Then try two calls in a row: shared-state bugs often do not appear on the first call.

## A signature is a promise to callers

A signature tells callers which choices are accepted. In `greeting(name, punctuation="!")`, `name` is required and `punctuation` has a ready value. `greeting("Maya", ".")` passes both by position; `greeting("Maya", punctuation=".")` names the choice being changed. A parameter cannot receive both a positional and a keyword argument in one call. `greeting("Maya", name="Leo")` raises `TypeError` before the function runs because `name` receives two values. This is an argument binding error, not a string operation error inside the function.

Parameter order also matters. An ordinary parameter with a default follows required parameters. For a function with easy-to-confuse options, `*` in the signature can require later parameters to be passed by keyword. A caller can understand `punctuation="."` more easily than an unnamed second string. Add such a rule when it clarifies the call; the reader still needs to trace which value goes into which parameter.

## Why does a mutable default surprise us?

When Python executes `def`, it creates a function object and evaluates the default expressions then. The function object keeps those values across later calls. If a default is `[]`, `append()` changes the retained list, so the second call sees the first call's item. With `None`, we retain an immutable marker and create a new list in the body whenever that marker appears. `items is None` checks exactly that marker. `if not items` would also treat an empty list deliberately supplied by the caller as “not passed”, causing the function to ignore the caller's object.

## Three common mistakes

The first mistake is omitting a required parameter. Python never enters the body because there is no value for `name`:

```python
def greeting(name, punctuation="!"):
    return f"Hello, {name}{punctuation}"
print(greeting())
```

```text
Traceback (most recent call last):
TypeError: greeting() missing 1 required positional argument: 'name'
```

Supply the name at the call site:

```python
def greeting(name, punctuation="!"):
    return f"Hello, {name}{punctuation}"
print(greeting("Maya"))
```

```text
Hello, Maya!
```

The second mistake is filling one parameter twice. `"Maya"` already goes into `name` by position; `name="Leo"` attempts to fill it again:

```python
def greeting(name, punctuation="!"):
    return f"Hello, {name}{punctuation}"
print(greeting("Maya", name="Leo"))
```

```text
Traceback (most recent call last):
TypeError: greeting() got multiple values for argument 'name'
```

Choose one way to pass `name`:

```python
def greeting(name, punctuation="!"):
    return f"Hello, {name}{punctuation}"
print(greeting("Leo", punctuation="."))
```

```text
Hello, Leo.
```

The third mistake produces no traceback, which makes it easy to miss. The default list below is created once when `def` runs. The second call's `append` changes that same list:

```python
def add(item, items=[]):
    items.append(item)
    return items
print(add("red"))
print(add("blue"))
```

```text
['red']
['red', 'blue']
```

If calls that omit the list need independent results, use `None` as a marker and create the list in the body:

```python
def add(item, items=None):
    if items is None:
        items = []
    items.append(item)
    return items
print(add("red"))
print(add("blue"))
```

```text
['red']
['blue']
```

## Boundaries to remember

`None` is a marker chosen by this function, not magic syntax. A caller that explicitly passes `None` is also treated as “no list supplied.” If `None` is a meaningful input of its own, use a different marker. Do not replace `items is None` with `if not items`: an empty list deliberately supplied by the caller is false too, and the function would silently discard that object and create another list.

A default is an object retained by the function object, not a piece of code re-executed at every call. The same applies to an expression that obtains a time or other data: its value reflects when the function was defined. Sharing a very large collection may avoid recreating it, but if the function changes it, the shared state needs an explicit design. When calls should not share state, a marker and construction inside the body are easier to reason about.

## Takeaways

- Positional arguments bind to parameters in order; keyword arguments bind by name.
- A missing required parameter or one filled twice raises `TypeError` before the body runs.
- Default expressions are evaluated when a function is defined, not on each call.
- A mutable default that is changed retains those changes for later calls.
- Use `None` as a marker and create a collection in the body when calls need separate objects.
- Passing an existing list may let the function modify that list; state this rule clearly.

Next, we will use functions and loops to build a new collection with a comprehension. You will still need to track which input is read, which value is produced, and whether any object is changed.
