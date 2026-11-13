---
schema_version: 1
title: "Wrapping Functions with Decorators and wraps"
description: "Add behavior around a call while preserving original metadata."
---

# Wrapping Functions with Decorators and wraps

## Add the same surrounding behavior to several functions

Repeating a logging statement inside every operation mixes supporting behavior with the main calculation. A wrapper can add that behavior while reusing the original function.

A **decorator** receives an object, commonly a function, and returns a replacement. `trace` creates and returns `wrapper`; the closure preserves access to `func`.

```text
Caller invokes award(10)
       ↓
wrapper receives arguments
       ↓ prints running
func(10) runs original function
       ↓ returns 15
wrapper returns 15 to caller
```

`@trace` corresponds to defining the function and then assigning `award = trace(award)`. The name subsequently refers to the decorator's result.

`*args` and `**kwargs` collect arguments. In `func(*args, **kwargs)`, they unpack them for forwarding, so the wrapper is not restricted to one score parameter.

## Follow one execution

```python
from functools import wraps
def trace(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        print("running")
        return func(*args, **kwargs)
    return wrapper

@trace
def award(score):
    return score + 5

print(award(10))
print(award.__name__)
```

```text
running
15
award
```

Calling award(10) enters the wrapper, prints running, and forwards 10. The original returns 15. The wrapper’s return hands 15 back to the caller. The final line still sees the name award because of wraps.

## Expand the assignment behind decorator syntax

This example calls the decorator explicitly instead of using `@` on the business function. The replacement wrapper preserves the result while adding surrounding messages.

```python
from functools import wraps

def trace(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        print("before")
        result = func(*args, **kwargs)
        print("after")
        return result
    return wrapper

def double(value):
    return value * 2

double = trace(double)
print(double(3))
```

```text
before
after
6
```

The messages surround calculation before the caller prints 6. If the original raises, `after` is skipped here. Guaranteed exit work needs `finally`; merely placing a statement after a call does not guarantee cleanup.

## Forward the result as well as the call

Without `return func(...)`, the original runs but its result is discarded and callers receive `None`. This wrapper must preserve arguments, results, and exception propagation.

The example wraps synchronous functions. An asynchronous function may need an async wrapper that awaits the underlying work. Decorator syntax does not make every wrapper suitable for every callable.

## Preserve useful metadata

Without `functools.wraps`, the visible name and docstring can describe the wrapper instead of the original. `wraps` copies metadata and sets `__wrapped__`, so the example still reports `award`. It does not fix incorrect forwarding behavior.

Stacking `@outer` above `@inner` produces `outer(inner(function))`. Application during definition and entry order during calls are related but distinct.

Use decorators for clear repeated surrounding behavior. Excessive wrapping can hide what a function does. Next, waiting tasks make execution timing especially important.
