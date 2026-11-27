---
schema_version: 1
title: "Wrapping Functions with Decorators and wraps"
description: "Add behavior around a call while preserving original metadata."
---

# Wrapping Functions with Decorators and wraps

A function is an object: we can bind another name to it, pass it to another function, and call it later. A **decorator** uses that ability to receive a function and return a replacement function. The `@decorator` syntax is shorthand for rebinding the function's name.

## Read the wrapper before the `@`

```python
from functools import wraps

def trace(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        print("calling", function.__name__)
        return function(*args, **kwargs)
    return wrapper

@trace
def greet(name):
    return f"Hello, {name}"

print(greet("Maya"))
```

```text
calling greet
Hello, Maya
```

When `greet` is defined, Python passes that function to `trace()` and binds the name `greet` to the returned `wrapper`. Later, `greet("Maya")` enters the wrapper. It prints a line, calls the original function with the same arguments, and **returns** the original result. Forgetting `return` makes callers receive `None` even if the original function produced the right string.

`*args` and `**kwargs` forward positional and keyword arguments without requiring the wrapper to know every decorated signature. `@wraps(function)` preserves metadata such as the original `__name__` and docstring; without it, introspection may only see `wrapper`.

## Expand `@` into an assignment

To understand a decorator, temporarily remove the `@` syntax. After defining `greet`, Python effectively performs `greet = trace(greet)`. The name now refers to the wrapper returned by `trace`. The original function still exists because the wrapper keeps a reference to it in a closure. Calling `greet("Maya")` runs the wrapper first and then the original function. The assignment makes clear that a decorator replaces the object bound to a name; it is not merely a comment on the definition.

A decorator factory adds another level. `@limit(3)` first calls `limit(3)` to obtain a decorator, and that decorator receives the function. Before writing a parameterized decorator, count the functions and call times at each level. Many “ran too early” bugs come from calling the target during definition rather than returning a wrapper for later calls.

## A decorator runs at two moments

The outer `trace(function)` runs when the function is defined and decorated. The inner `wrapper(...)` runs **each time** a caller invokes the decorated function. Distinguishing these moments helps explain a print happening too early or state unexpectedly shared across calls.

Decorators fit behavior around a call, such as logging or a shared check. They should not silently change a result's meaning without telling callers. In the Concurrency section, asynchronous functions are objects too, but their wrappers must respect `await`.

## Preserve the original contract

`*args` collects positional arguments into a tuple; `**kwargs` collects keyword arguments into a dictionary. `function(*args, **kwargs)` forwards them. Forwarding arguments is only half the contract. A wrapper should also return the result or propagate exceptions as intended. A logging decorator that forgets `return` makes every caller receive `None`. A decorator that catches all exceptions and returns a default may hide important errors. State explicitly which behavior surrounds the original call and whether results or errors change.

`@wraps(function)` copies useful metadata such as `__name__` and `__doc__`, and sets `__wrapped__` to the original function. That helps documentation, introspection, and tests. It does not make the wrapper behavior correct; your code still has to do that. Each layer in a stack of decorators should preserve metadata.

## Order of stacked decorators

With `@outer` above `@inner`, Python applies `inner` first and then `outer`: the final name receives `outer(inner(function))`. On a call, the outer wrapper starts before the inner one. Order can change behavior: checking permission before caching is different from caching before checking permission. Read bottom-up for application at definition time and outside-in for execution at call time.

Check: without `return` before the original call, the first line remains `calling greet` but the second prints `None`. Without `@wraps`, the call still returns `Hello, Maya`, while `greet.__name__` becomes `wrapper`. These are separate wrapper responsibilities.
## Variation: remove @ to see the assignment

A decorator is a function that accepts a function. We can write the assignment explicitly and get the same behavior:

```python
def trace(function):
    def wrapper(name):
        print("calling")
        return function(name)
    return wrapper

def greet(name):
    return f"Hello, {name}"

greet = trace(greet)
print(greet("Maya"))
```

```text
calling
Hello, Maya
```

`trace(greet)` runs when the name is rebound; `wrapper("Maya")` runs later when a caller uses that name. The original function still exists because the wrapper holds a reference to it in a closure. `@trace` simply combines definition and rebinding into readable syntax.

## Three wrapper mistakes

**Forgetting to return the original result.** The wrapper still calls the function and may log, but its caller gets `None`:

```python
def trace(function):
    def wrapper(name):
        print("calling")
        function(name)
    return wrapper

@trace
def greet(name):
    return f"Hello, {name}"

print(greet("Maya"))
```

```text
calling
None
```

Use `return function(name)`. If a decorator deliberately changes the return value, describe its new contract; one that only logs should preserve the old value.

**Forgetting to forward keyword arguments.** A wrapper that accepts only positional arguments rejects a valid call to the original function:

```python
def trace(function):
    def wrapper(*args):
        return function(*args)
    return wrapper

@trace
def greet(name):
    return f"Hello, {name}"

print(greet(name="Maya"))
```

```text
TypeError: trace.<locals>.wrapper() got an unexpected keyword argument 'name'
```

The wrapper has only `*args`, so the keyword has nowhere to go even though the original function accepts it. A general fix is `def wrapper(*args, **kwargs): return function(*args, **kwargs)`. A successful positional call does not prove a wrapper handles every function call.

**Omitting `@wraps` and losing metadata.** Behavior may be right while introspection sees the wrapper's name:

```python
def trace(function):
    def wrapper(*args, **kwargs):
        return function(*args, **kwargs)
    return wrapper

@trace
def greet(name):
    return f"Hello, {name}"

print(greet.__name__)
```

```text
wrapper
```

Place `@wraps(function)` above `wrapper` after importing it from `functools`. Metadata does not change the greeting's output, but documentation, tracebacks, and inspection tools become easier to interpret.

## Edge cases and wrapping order

A decorator can be applied twice. With `@outer` above `@inner`, Python creates `outer(inner(function))`; at call time the outer wrapper starts before the inner one. If a wrapper catches exceptions or caches results, order can change behavior substantially. `@wraps` preserves metadata but does not guarantee correct arguments, return values, or exceptions. With an async function, a synchronous wrapper calling it only gets a coroutine object. To preserve async execution, use an `async def` wrapper that `await`s the original function. The concurrency section gave you the await model to see why.

## Summary

- A decorator accepts a function and returns a replacement function.
- `@decorator` is shorthand for rebinding the function name.
- A wrapper should forward arguments and return values according to the original contract.
- `@wraps` preserves metadata so inspection identifies the wrapped function.
- The order of several decorators affects the call path and can change behavior.

The next lesson moves to `asyncio`. Remember that an async function is also an object, but its coroutine needs `await` to run.
