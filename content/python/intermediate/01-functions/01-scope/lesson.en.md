---
schema_version: 1
title: "Local Variables and Scope"
description: "Determine which name a function resolves."
---

# Local Variables and Scope

## Reusing a name in different parts of a program

A whole report may use the label `all`, while a daily-report function needs `daily`. If every name shared one namespace, a local choice could accidentally change another part's data.

Python resolves names through **scopes**. A name assigned in a function is normally local to that call. Names outside functions belong to the module scope. Both scopes can contain `label` with different bindings.

```text
Module scope
label ──▶ "all"

A call to daily_label()
label ──▶ "daily"
```

Inside the function, Python searches local names first, then relevant enclosing scopes, the module, and built-ins. Start by distinguishing names managed by a function from names at file level.

Parameters are local names too. Several functions can use `value` without sharing one binding. Scope gives each part a working space.

## Follow one execution

```python
label = "all"
def daily_label():
    label = "daily"
    return label
print(daily_label())
print(label)
```

```text
daily
all
```

While daily_label runs, the assignment binds a local label. The return reads it and produces daily. After the call finishes, the outer print looks up the module label and finds all.

## A local name can refer to a shared object

The parameter is local, but its list may belong to the caller. Appending and then rebinding demonstrate which change remains visible outside.

```python
def update(rows):
    rows.append("B")
    rows = ["C"]
    return rows

original = ["A"]
result = update(original)
print(original)
print(result)
```

```text
['A', 'B']
['C']
```

The original gains B through mutation. Rebinding the local name to C leaves the original intact, and that new list reaches the caller through `return`. Analyze both names and objects when reasoning about side effects.

## Assignment affects the function's interpretation

If a function reads `label` and assigns it later, Python normally treats it as local throughout that body. Reading it before its assignment can raise `UnboundLocalError`, even when a module-level name exists.

`global` can direct assignment to module scope. For calculations, explicit parameters and returned results usually make dependencies easier to follow than hidden module-level changes.

## Local names do not imply copied data

A local parameter can refer to the caller's list. Calling `append()` through that parameter changes the shared object; rebinding the parameter changes only the local name. Scope concerns names, while mutation concerns objects.

The example returns `daily` from the function and still prints `all` outside it. Identical spelling does not imply one binding. Share data deliberately through clear interfaces. Next we examine a default value that can unexpectedly be shared across calls.
