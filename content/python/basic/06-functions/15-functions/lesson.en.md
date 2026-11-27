---
schema_version: 1
title: "Parameters and return"
description: "Write a function that takes inputs and returns a result to its caller."
---

# Parameters and return

When a group of operations needs to be reused, we can put it in a **function**. A function has a name, receives input through **parameters**, runs its body when called, and can send a value back with `return`.

## From definition to call

```python
def greeting(name):
    return f"Hello, {name}"

print(greeting("Maya"))
print(greeting("Leo"))
```

```text
Hello, Maya
Hello, Leo
```

The `def` statement **defines** the function; its body does not run at that point. When Python reaches `greeting("Maya")`, the string `"Maya"` is an **argument** passed to parameter `name`. The function builds a new string and returns it. The second call runs the same body with a different argument.

`return` ends that call and gives a value back to the calling expression. Thus `print(greeting("Maya"))` receives and displays the returned string. If `greeting()` printed instead of returning, it would display text but the caller would not receive that string for further work. Those actions are not interchangeable.

## Definition, call, and local scope

Executing `def greeting(name):` creates a function object and binds `greeting` to it. The body has not run. Only at a call does Python bind an argument to the parameter and execute the indented block. Because a script runs in order, a call before its `def` statement has executed cannot find the function name yet.

An argument is a value at the call site; a parameter is the name in the definition that receives it. In `greeting("Maya")`, `"Maya"` is the argument and `name` the parameter. Each call has its own binding. The old value of `name` does not carry into the next call, allowing the same function to handle `"Maya"` and then `"Leo"` without changing its body.

A name created in a function usually belongs to that call's local scope. After `greeting("Maya")`, outside code cannot read `name` simply because the parameter once existed. Receive the returned value instead: `message = greeting("Maya")`. `message` is an outside name for the returned string; `name` remains a function parameter.

## A function should answer a clear question

We can use returned values inside another expression:

```python
def double(value):
    return value * 2

total = double(4) + double(6)
print(total)
```

```text
20
```

Each call returns a value, so the calls can be combined in one calculation. A function that only prints its result would not support this use.

When writing a function, identify the input it needs, the value it should return, and whether its body is trying to do too many unrelated jobs. In the next lesson, small inputs will help us check whether a function keeps its promise.

`return` ends a call at that point. Statements later on the same path do not run. If the body ends without reaching `return`, Python returns `None`. A function that only calls `print()` can therefore produce visible output while its call still has value `None`. Separate what a reader sees from what the calling code receives.

Describe the input clearly too. `double(value)` intends a number; passing a string may make `* 2` repeat text instead of producing twice a number. Python follows the actual object's type, not an unstated intention in the function name. Before writing the body, state the accepted type, the returned type, and any special cases.

**Check:** `double(4) + double(6)` is 20 because the calls return 8 and 12 before addition. If `double()` only printed numbers without returning them, both calls would return `None`, so addition could not produce 20. With no `return`, `type(double(4)).__name__` is `NoneType` even if a `print()` in the body displayed a line. That is the difference between output and return value.
## Three argument and return-value mistakes

**Printing instead of returning.** The caller receives `None` even though a greeting appeared on screen:

```python
def greeting(name):
    print(f"Hello, {name}")

message = greeting("Maya")
print(message)
```

```text
Hello, Maya
None
```

If a caller needs to save or combine the greeting, make the body `return f"Hello, {name}"`. Let the caller choose when to print. Visible output and the call's value are separate data paths.

**Omitting a required argument.** Parameter `name` needs a value at each call:

```python
def greeting(name):
    return f"Hello, {name}"

print(greeting())
```

```text
TypeError: greeting() missing 1 required positional argument: 'name'
```

Call `greeting("Maya")`. A later lesson's default parameters can make arguments optional, but without a default Python cannot guess the name you wanted.

**Reading a parameter outside local scope.** A name inside a function does not automatically exist outside it:

```python
def greeting(name):
    return f"Hello, {name}"

greeting("Maya")
print(name)
```

```text
NameError: name 'name' is not defined
```

Assign `message = greeting("Maya")` and read `message`. `return` bridges a local calculation to the caller; a parameter is a name for the active call only.

## Edge cases and calling rules

`greeting("")` still returns `"Hello, "` because the body does not reject an empty name. `double("A")` returns `"AA"` because `*` on a string repeats it; a function name does not enforce a numeric input type. If a function needs a particular type, describe and validate that boundary. A `return` in one branch means later lines on that path do not run. A function with no `return` on another path returns `None` there.

## Summary

- `def` creates a function object; its body runs when called.
- An argument at the call site is assigned to a parameter for that call.
- `return` ends a call and supplies a value to its caller.
- `print` displays output and does not substitute for `return`.
- Parameters and local names do not appear outside the function automatically.

The next lesson uses small cases, especially empty input and boundaries, to check whether a function keeps its promise.
