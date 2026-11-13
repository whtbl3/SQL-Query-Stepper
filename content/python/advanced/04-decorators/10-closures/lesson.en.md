---
schema_version: 1
title: "Passing Functions and Building Closures"
description: "Create a filter that remembers a chosen threshold."
---

# Passing Functions and Building Closures

## One rule with several configurations

One report qualifies scores at 15, another at 20. Duplicating the whole function for a threshold difference is unnecessary. We can create functions that share behavior but retain configuration.

Functions are objects in Python. Names can refer to them, arguments can carry them, and functions can return them. Without calling parentheses, we pass the function itself rather than execute it.

`make_filter(minimum)` defines and returns `passes`, which refers to `minimum` in its enclosing scope. Retaining access to that binding after the outer call finishes forms a **closure**.

```text
make_filter(15)
     ↓
passes function ── retains minimum = 15
     ↓ called with each score
returns score >= minimum
```

A closure packages a small configuration with behavior without requiring a separate class.

## Follow one execution

```python
def make_filter(minimum):
    def passes(score):
        return score >= minimum
    return passes

print(list(filter(make_filter(15), [10, 15, 20])))
```

```text
[15, 20]
```

The call make_filter(15) creates a passes function that can read that call’s minimum. filter passes 10, 15, and 20 to it in turn. Only the last two checks return True.

## Each factory call retains separate configuration

Two filters receive the same score of 17. Their shared comparison logic produces different answers because each factory call supplies its own threshold.

```python
def make_filter(minimum):
    def passes(score):
        return score >= minimum
    return passes

basic = make_filter(15)
advanced = make_filter(20)
print(basic(17))
print(advanced(17))
```

```text
True
False
```

17 passes the 15 threshold but fails 20. No global threshold is repeatedly overwritten. A closure neatly packages small configuration with a clear input/output behavior.

## Read from the inside outward

`make_filter(15)` returns a one-score predicate. `filter` applies it to the scores and returns an iterator. `list(...)` consumes that iterator to display `[15, 20]` without changing the source.

Store the result as `passes_basic = make_filter(15)` for reuse. Another call with 20 creates a separate enclosing scope. Python retains the necessary bindings rather than copying the function as text.

## Bindings are not always snapshots

Functions created in one loop can share its loop-variable binding and observe its final value when called later. This is often called late binding. A factory parameter, as used here, creates distinct scopes for separate configurations.

`nonlocal` allows rebinding a name in an enclosing function scope, unlike `global`, which targets module scope. Stateful closures can be useful, but several state fields and operations may fit a class more clearly.

Decorators next receive and return functions. A closure lets the wrapper remember the original function it must call.
