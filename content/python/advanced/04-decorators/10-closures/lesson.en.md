---
schema_version: 1
title: "Passing Functions and Building Closures"
description: "Create a filter that remembers a chosen threshold."
---

# Passing Functions and Building Closures

## Pass a function without calling it

In Python, a function is an object. You can give it another name, store it in a collection, or pass it to another function. `transform` is a function object; `transform(...)` is a call that produces a result. The parentheses make the difference.

A function defined inside another function can keep using names from the outer call even after the outer function has finished. The inner function together with the names it retains forms a **closure**.

## A retained value

```python
def make_filter(minimum: int):
    def accepted(score: int) -> bool:
        return score >= minimum
    return accepted

passes = make_filter(70)
print(passes(75))
print(passes(60))
```

```text
True
False
```

`make_filter(70)` returns `accepted`; it does not call it. After `make_filter` finishes, `accepted` can still read `minimum` from that call. Calling `make_filter(90)` creates another closure with its own value.

## Where is the captured name?

When `make_filter(70)` runs, Python creates a scope for that call and binds `minimum` to `70`. It creates `accepted` within that scope and returns the function. Even after `make_filter` finishes, the returned function retains access to the name it needs. That is why `passes(75)` can still compare with `70`. A call to `make_filter(90)` creates another scope; the two closures do not share one `minimum`.

A subtle point is that a closure retains a binding, not always a frozen copy of the value at definition time. If an enclosing function changes the name before the inner function runs, the inner function may see the newer value. Functions created in a loop within one scope can all observe the loop name after the loop ends. To give each function its own value, create a new scope with a factory or deliberately bind a default argument. Understand the binding time rather than memorizing a trick.

## A closure retains a name, so changes matter

A closure does not merely snapshot a value at the `def` line. It refers to a name in its surrounding scope. This matters when creating functions in a loop: if they retain the same changing name, they may all see its final value. When each function needs its own value, create a new scope for each or deliberately bind a value through a default parameter.

A closure suits a short behavior with little state. If state grows, several methods are needed, or attributes should be visible directly, a callable object with `__call__` may be clearer. The next decorator lesson uses a closure to wrap another function.

## Function object versus function call

In `predicate = make_filter(70)`, the right side calls the factory and returns a function object; `predicate` holds that object. In `predicate(75)`, you call the held function. Passing `predicate(75)` to a function that expects a callback passes a Boolean result, not a callback. Checking where the parentheses appear separates passing behavior from executing it.

Functions also have identity. Two calls to `make_filter(70)` create distinct function objects, even if both return the same answers for every score. Each closure can carry its own configuration or state. Do not infer that two callbacks are the same object because they happen to behave alike.

## When a closure becomes hard to follow

A closure can retain mutable state and use `nonlocal` to rebind an enclosing name. That works for a small counter, but a larger state with reset, inspection, and several operations is often clearer as a class. A class exposes state as instance attributes and can name several methods. A closure suits one short behavior configured at creation, as in this threshold filter.

Check: `low = make_filter(50)` returns `True` for `75`, while `high = make_filter(90)` returns `False`. Each closure reads its own `minimum` binding rather than a shared global.
## Variation: two independent configurations

Each factory call makes a separate binding for `minimum`:

```python
def make_filter(minimum):
    def accepted(score):
        return score >= minimum
    return accepted

low = make_filter(50)
high = make_filter(90)
print(low(75), high(75))
```

```text
True False
```

`low` and `high` use the same `accepted` code, but each function object keeps the scope of its creation call. This configures a short behavior without passing the threshold on every check.

## Three timing and binding mistakes

**Calling a callback too early.** `make_filter(70)` returns a function; immediately adding `(75)` calls it and produces a Boolean:

```python
def make_filter(minimum):
    def accepted(score):
        return score >= minimum
    return accepted

callback = make_filter(70)(75)
print(callback(80))
```

```text
TypeError: 'bool' object is not callable
```

If a recipient needs a callback, pass `make_filter(70)` without the following call. Then `callback` is a function, called only when a score is available.

**Assuming a loop variable is captured separately on every turn.** These functions all read `limit` when called, after the loop has ended:

```python
checks = []
for limit in range(3):
    checks.append(lambda value: value >= limit)
print([check(1) for check in checks])
```

```text
[False, False, False]
```

All see `limit == 2`. For three thresholds `0`, `1`, and `2`, make a new scope with a factory such as `make_filter(limit)` on each turn. There is no exception, but the result differs from a common expectation.

**Reassigning an outer name without `nonlocal`.** Assignment in the inner function makes Python treat that name as local there:

```python
def counter():
    count = 0
    def next_count():
        count = count + 1
        return count
    return next_count

print(counter()())
```

```text
UnboundLocalError: cannot access local variable 'count' where it is not associated with a value
```

Add `nonlocal count` at the start of `next_count`. It says the assignment updates the enclosing scope's binding instead of making a new local name. With many state fields, class attributes may read more clearly.

## Edge cases and limits

A closure keeps a reference to its bound object; it does not copy a mutable object automatically. If it holds a list and a caller later changes that list, its behavior may change. An integer threshold is immutable, making this example simpler. Two closures from separate calls may produce identical output without being the same function object. When a callback needs several inspectable or resettable state fields, a class with `__call__` may fit better. For one short predicate with a fixed threshold, a closure keeps code close to its configuration.

## Summary

- A function is an object that can be named, passed, and called later.
- A closure keeps access to bindings from its creation scope.
- Separate factory calls make closures with separate state.
- A loop variable may be read late, making several closures see its final value.
- Use `nonlocal` when an inner function must reassign an outer binding.

The next lesson uses a closure to make a decorator that preserves arguments, return values, and metadata while wrapping a function.
