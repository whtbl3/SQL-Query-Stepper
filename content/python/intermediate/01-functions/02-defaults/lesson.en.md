---
schema_version: 1
title: "Keyword Arguments and Defaults"
description: "Use None to create a fresh list per call."
---

# Keyword Arguments and Defaults

## Callers need not repeat every option

An add-row function can create a list when none was supplied or append to an existing one. Defaults express this choice without maintaining two nearly identical functions. Keyword arguments such as `add_row(row="An")` make the argument's role explicit; the parameter name becomes part of that interface.

Default expressions are evaluated when the function definition executes, not afresh on every call. Using `[]` as a default can therefore share one list across calls and retain previously appended rows.

```text
A list as the default
call 1 ─┐
        ├──▶ one shared default list
call 2 ─┘

Default None, create [] in the body
call 1 ───▶ new list 1
call 2 ───▶ new list 2
```

Here `None` means “no list supplied.” The body creates a fresh list for that call and uses `is None` to recognize the marker.

## Follow one execution

```python
def add_row(row, rows=None):
    if rows is None:
        rows = []
    rows.append(row)
    return rows
print(add_row(row="An"))
print(add_row(row="Mai"))
```

```text
['An']
['Mai']
```

Both calls omit rows and enter the branch that creates a fresh list. The first prints only An. The second prints only Mai. The keyword row makes the argument’s role explicit.

## A default can retain earlier call data

This deliberately shared default illustrates the mechanism rather than the recommended repair. Omitting `rows` reuses the object created during definition.

```python
def add_row(row, rows=[]):
    rows.append(row)
    return rows

print(add_row("An"))
print(add_row("Mai"))
```

```text
['An']
['An', 'Mai']
```

The second call contains both names despite receiving only Mai. The main `None` version moves list creation into the call when no list was supplied. Creation timing explains the behavior.

## Supplying an existing list

Given `existing = ["Bình"]`, calling `add_row("An", existing)` makes `rows` refer to that same list. The allocation branch is skipped and the caller observes the append. This deliberate mutation belongs in the function's contract.

Do not casually replace `rows is None` with `if not rows`. An explicitly supplied empty list is falsey too; that test would replace it and stop updating the object the caller provided.

## Read the call interface

Positional arguments match parameter order; keyword arguments name their destinations. A parameter cannot receive two values in one call. Keywords help when several options have the same type and could be swapped unnoticed.

`*args` collects additional positional arguments into a tuple, and `**kwargs` collects keyword arguments into a dictionary. Decorators later use these to forward calls. A concrete signature is clearer when the roles are already known.

The key is knowing when a default is created and whether it can be modified. Defaults such as `None`, numbers, and strings are often straightforward.
