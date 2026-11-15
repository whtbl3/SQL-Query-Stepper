---
schema_version: 1
title: "Callable Objects"
description: "Use `__call__` to give an object state and function-like call syntax."
---

# Callable Objects

## Functions are not the only callable things

You know the syntax `function(argument)`. In Python, an instance can use that syntax too if its class defines the special method `__call__`. The instance is then a **callable object**.

```python
class Prefixer:
    def __init__(self, prefix: str):
        self.prefix = prefix

    def __call__(self, text: str) -> str:
        return self.prefix + text

label = Prefixer("tag:")
print(callable(label))
print(label("blue"))
```

```text
True
tag:blue
```

`label("blue")` leads to `Prefixer.__call__(label, "blue")`. As with other instance methods, `self` is the instance being called. The built-in `callable()` tells you whether an object supports call syntax; it does not promise that every argument is valid.

## Call syntax goes through the type

An instance becomes callable when its class defines `__call__`. In `label("blue")`, Python finds the special method on `Prefixer` and passes `label` as `self` and `"blue"` as the argument. It is the familiar instance-method mechanism connected to parentheses. Attaching an attribute named `__call__` to one instance is not the reliable way to make that instance callable; special-method lookup for this operation uses the type.

The built-in `callable(label)` returns `True` because the object supports call syntax. It does not prove that `label()`, `label(42)`, or every argument combination works. The `__call__` signature still matters. Calling without `text` raises `TypeError`. An API that accepts a callback usually has a contract for arguments and return values beyond the Boolean answer from `callable()`.

## State survives several calls

A callable object can keep state in instance attributes. Two instances of the same class keep independent state, just as the instances you studied earlier do.

```python
class Numberer:
    def __init__(self):
        self.count = 0

    def __call__(self, text: str) -> str:
        self.count += 1
        return f"{self.count}:{text}"

number = Numberer()
print(number("red"))
print(number("blue"))
```

```text
1:red
2:blue
```

A closure can also keep state. A callable class is useful when state should be visible through attributes, the object needs another method such as `reset()`, or several instances need separate settings. Because the instance can be called like a function, it can be passed anywhere that accepts a callable. The next Strategy lesson uses that ability to replace behavior.

## State per call and per instance

`Numberer` stores `count` on the instance. A call increments it before building the string, so the first result starts with `1`. The next call on the same `number` sees the updated state and produces `2`. A new `other = Numberer()` starts again at `0`. The instances share the code of `__call__`, not the `count` value.

State means a callback's result can depend on call history. That may be desirable for a counter, cache, or rate limiter, but tests must control call order. A pure function that gives the same output for the same input is easier to predict. When using a callable object, expose important state clearly through attributes or named methods. If resetting matters, a `reset()` method is clearer than a secret assignment to an internal field.

## Compare functions, closures, and callable classes

A plain function is concise when behavior needs no state or configuration. A closure retains a small amount of configuration from its creating scope, like the earlier threshold filter. A callable class helps when there are several fields, multiple operations on shared state, or a useful explicit type for a configured object. All three can be passed where a callable is required. Choose the form that makes the stored data and its changes easiest to understand.

A callable object can also have `reset`, `describe`, or properties. If it has many different operations, however, call syntax alone may become ambiguous. Give the main operation a clear meaning.

A callback passed to another system may live longer than its creator expects. If a callable instance holds a file or connection, define who closes it and when. Compact call syntax does not remove responsibility for the lifetime of its state.

Check: after the two calls on `number`, a new `other = Numberer()` returns `"1:green"` for `other("green")`. Its `count` is independent of `number.count`.
## Variation: two counters have independent state

Make two instances to see where `count` lives:

```python
class Numberer:
    def __init__(self):
        self.count = 0

    def __call__(self, text):
        self.count += 1
        return f"{self.count}:{text}"

first = Numberer()
second = Numberer()
print(first("red"))
print(first("blue"))
print(second("green"))
```

```text
1:red
2:blue
1:green
```

`first` has been called twice while `second` is on its first call. One implementation of `__call__` serves both, but each instance has its own `self.count`. When testing a stateful callback, create a new instance per test to avoid depending on earlier calls.

## Three calling and state mistakes

**Calling an instance without `__call__`.** A method with another name does not make an instance callable:

```python
class Prefixer:
    def format(self, text):
        return "tag:" + text

label = Prefixer()
print(label("blue"))
```

```text
TypeError: 'Prefixer' object is not callable
```

Call `label.format("blue")`, or define `__call__` on the class if call syntax is the intended interface. `callable(label)` is `False` in this version.

**Omitting an argument required by `__call__`.** `callable()` shows that call syntax is supported, not that a particular call matches its signature:

```python
class Prefixer:
    def __call__(self, text):
        return "tag:" + text

label = Prefixer()
print(callable(label))
print(label())
```

```text
True
TypeError: Prefixer.__call__() missing 1 required positional argument: 'text'
```

Call `label("blue")`. When passing a callback to another API, find out which arguments that API will supply.

**Putting a counter on the class when private state is wanted.** Mutation through the class name makes every instance see one count:

```python
class Numberer:
    count = 0

    def __call__(self):
        Numberer.count += 1
        return Numberer.count

first = Numberer()
second = Numberer()
print(first(), second(), first.count)
```

```text
1 2 2
```

If each numberer needs its own count, set `self.count = 0` in `__init__` and increment `self.count` in `__call__`. If a class-wide count is intended, this version may be correct. Choose according to the contract.

## Edge cases and limits

A callable object may accept empty input if `__call__` allows it, possibly returning only a prefix; define the rule. `callable(obj)` does not prove a callback returns the right type, avoids exceptions, or has no side effects. Instance state can be shared when the **same callable object** is passed to several consumers; they then increment one counter. For pure behavior without state, a plain function is usually simpler. For resettable state, add an explicit `reset()` method instead of relying on an obscure place to recreate the object.

## Summary

- A class defining `__call__` lets its instances use function-like parentheses.
- State in `self` belongs to one instance and persists across calls.
- `callable()` tests callability, not signature or result contracts.
- A class attribute can make instances see shared state when updated through the class.
- Choose a function, closure, or callable class by how much state must be managed.

The next lesson uses replaceable callables to apply Strategy and Command without requiring callers to know each implementation.
