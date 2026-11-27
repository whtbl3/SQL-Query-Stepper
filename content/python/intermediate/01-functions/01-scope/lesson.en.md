---
schema_version: 1
title: "Local Variables and Scope"
description: "Determine which name a function resolves."
---

# Local Variables and Scope

Suppose the main program holds a report status of `"draft"`. A function needs to print a trial label of `"ready"`, while the main program must still hold `"draft"` after the call. If you assume that every occurrence of `status` is the same name, that result seems contradictory. We need to know where Python looks up a name before asking what value it holds.

In Basic, you passed data into functions through parameters and received results through `return`. This lesson examines the less visible part: each function call gets a place for its temporary names. Understanding that place lets you read a traceback and predict what assignment changes instead of running code and guessing from the output.

A name does not mean one value slot shared by the entire program. A function creates its own **local scope**. When Python reads a name inside a function, it looks in local scope first and then in surrounding scopes. That rule explains how the same spelling can appear in two places without changing the same value.

## A model for lookup and syntax

A **scope** is an area in which Python looks up a name. **Global scope** contains names at module level, outside functions. **Local scope** contains parameters and names assigned during one function call. A nested function also has an **enclosing scope** in the function around it. When *reading* a name, Python searches in this order:

```text
Local → Enclosing → Global → Builtins
```

In `def show(value):`, `value` is a local parameter. If the body contains `result = value.upper()`, `result` is local too. `return result` sends the object back to the caller; it does not move the local name `result` into global scope. To keep the value, the caller assigns it, for example `label = show("draft")`. `print(result)` only displays a value; it does not return it.

*Assigning* follows a different rule from reading. Ordinary assignment inside a function creates or changes a local name. Python recognizes assignments in the function body before executing its lines. A read before an assignment is therefore still treated as a read of a local name. This leads to the `UnboundLocalError` shown later.

## One name, two places

```python
label = "outside"

def show():
    label = "inside"
    print(label)

show()
print(label)
```

```text
inside
outside
```

Inside `show()`, assignment creates a local `label`. The inner `print(label)` reads it. After the call ends, the outer name still refers to `"outside"`. Assignment inside the function does not automatically rebind the outer name.

| Step | Scope running | Name read | Value |
| --- | --- | --- | --- |
| Before `show()` | global | module `label` | `"outside"` |
| Inside `show()` | local | call's `label` | `"inside"` |
| After `show()` | global | module `label` | `"outside"` |

If you call `show()` again, Python creates a new local scope for that call. The second call does not reuse the first call's local name. That lets a function process multiple inputs without carrying temporary variables over from an earlier call.

Remove `label = "inside"` and Python will find no local `label`, so it reads the outer one. A function that also assigns to the name needs a closer look: the assignment position matters to an earlier read. The next section explains that rule.

## Try three variations before looking at errors

The first variation only *reads* global `team`; there is no assignment in the function, so lookup reaches the module. The second uses a parameter also called `team`, so the caller's value shadows the global name. The last passes a list into a function and changes that very list. These are three different questions about names and objects:

```python
team = "Blue"
def read_team():
    print(team)
def selected_team(team):
    print(team)
read_team()
selected_team("Red")
print(team)

tags = ["first"]
def add_tag(items):
    items.append("second")
add_tag(tags)
print(tags)
```

```text
Blue
Red
Blue
['first', 'second']
```

`selected_team("Red")` does not change global `team`. By contrast, `add_tag(tags)` changes the list because `items` and `tags` refer to the same object. If the function must preserve the original list, it needs to copy it before calling `append`. Scope does not copy data for you.

## Your name can shadow a builtin

Name lookup does not stop at local versus global scope. If you assign `len = 3` inside a function, `len(words)` in that function tries to call integer 3 and raises `TypeError`; Python does not continue to the builtin `len` because it already found a local name. A global name can shadow a builtin in a module too. Naming a variable therefore affects more than readability: matching a builtin can change the meaning of a later call. If a familiar call says an “object is not callable”, check what its name currently refers to.

## Assignment determines how a name is read

Suppose `label` already has a value outside a function, and inside the function you put `print(label)` before `label = "inside"`. Reading line by line, you might expect the print call to use the outer value because assignment has not happened yet. Python does not decide scope one line at a time. While analyzing the function, it sees that `label` is assigned in the body, so every read of that name in the function is local. The first read accesses a local name without a value and raises `UnboundLocalError`. Moving the assignment to the end does not turn the read into a global lookup.

Separate finding a name from changing an object. `label = "new"` rebinds a name to another object. By contrast, `items.append("blue")` changes the list object being referenced. If the caller supplied that list, it sees the new item even though the function never reassigns `items`. Scope answers “where does Python find the name?” Mutability answers “who sees changes to the object?” These are different questions. A function can use only local names and still alter an object owned by its caller.

## Nested scopes and function design

Python may search local scope, an enclosing function's scope, the module's global scope, and then builtins. This order is often called **LEGB**. An inner function can read a name from the outer function. If the inner function is returned, it can retain access to the scope that created it; that is the idea of a **closure**. Reading an outer name does not mean that assignment in the inner function automatically changes it. Ordinary assignment creates a local name unless you declare another rule.

`global` and `nonlocal` allow rebinding in outer scopes, but make the location of state changes harder to see. For a calculation, passing a value as a parameter and returning the result with `return` usually makes a clearer promise. When reading code, identify which scope assigns a name, whether the object is mutable, and whether the function returns a result or merely prints it. If `show()` only prints, the outer value stays the same; to receive a new value, the caller must use a returned result or deliberately share a mutable object.

## Three common errors and their fixes

First, you may see a global `state` with a value and expect the function to read it in `print`. But the later assignment to `state` classifies it as local throughout the function:

```python
state = "draft"
def publish():
    print(state)
    state = "live"
publish()
```

```text
Traceback (most recent call last):
UnboundLocalError: cannot access local variable 'state' where it is not associated with a value
```

Pass the current value as a parameter and return the new value to make the data flow explicit:

```python
state = "draft"
def publish(current):
    print(current)
    return "live"
state = publish(state)
print(state)
```

```text
draft
live
```

Second, the local name `code` does not exist outside the function, even after the function has run:

```python
def make_code():
    code = "A1"
make_code()
print(code)
```

```text
Traceback (most recent call last):
NameError: name 'code' is not defined
```

Return the value, then bind the result in the caller:

```python
def make_code():
    code = "A1"
    return code
code = make_code()
print(code)
```

```text
A1
```

Third, assigning an integer to `len` shadows the built-in function. Python finds the integer and does not continue to the builtin:

```python
len = 3
print(len(["a", "b"]))
```

```text
Traceback (most recent call last):
TypeError: 'int' object is not callable
```

Give the count another name so `len` still refers to the function:

```python
label_count = 3
print(len(["a", "b"]))
print(label_count)
```

```text
2
3
```

If a familiar call reports that an “object is not callable,” look for an assignment that changed the function's name. If you see `NameError`, ask which scope created the name. For `UnboundLocalError`, check every assignment to that name in the function, including ones after the failing line.

## Boundaries and limits

A name holding `0`, `None`, or an empty list is still a name that lookup has found. Python does not skip it and search another scope because its value looks “empty.” Conversely, a name never bound in any searched scope raises `NameError`. A local name pointing to a large list does not copy the list: scope determines where to find a reference, not the object's size.

Nested functions add an enclosing scope. An inner function can read an outer function's name; if returned, it can retain access to that scope. That is a **closure**, examined more fully in Advanced. `global` and `nonlocal` permit rebinding in more distant scopes, but should not be used merely to avoid passing a parameter. As more functions change shared state, the source of a value at a particular line becomes harder to follow.

## Takeaways

- Python looks up a name in Local → Enclosing → Global → Builtins order and uses the closest match.
- Parameters and names assigned in a function are usually local to each call.
- Assignment in a function makes a name local even at an earlier read.
- `return` gives a value back to the caller; `print` merely displays it.
- The scope of a name differs from the mutability of the object it refers to.
- Shadowing a builtin such as `len` can make a familiar call raise `TypeError`.

Next, we will see how calls match arguments to parameters and how default values survive multiple calls. The question “which call owns this name?” will help explain why a default list can outlive a local scope.
