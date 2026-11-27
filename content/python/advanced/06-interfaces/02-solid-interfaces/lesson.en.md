---
schema_version: 1
title: "Designing Through Interfaces"
description: "Apply Open/Closed and Dependency Inversion to collaborating classes."
---

# Designing Through Interfaces

## When a class knows too many other classes

Imagine editing a chain of `if` statements in the main processing function whenever a formatter is added. That function must know every formatter by name. It grows with each option, and a small change can affect an old branch.

The **Open/Closed Principle** suggests another direction: stable processing code should keep working when a new formatter is added. Extend it with an object that follows the same interface instead of adding another branch to the old function.

The **Dependency Inversion Principle** fits the same design. High-level processing receives an object through the interface it needs; it does not create and depend on one concrete formatter.

## Supply behavior from outside

```python
from typing import Protocol

class Formatter(Protocol):
    def format(self, text: str) -> str:
        ...

class UpperFormatter:
    def format(self, text: str) -> str:
        return text.upper()

class BracketFormatter:
    def format(self, text: str) -> str:
        return f"[{text}]"

def render_all(formatter: Formatter, items: list[str]) -> str:
    return " | ".join(formatter.format(item) for item in items)

print(render_all(BracketFormatter(), ["red", "blue"]))
```

```text
[red] | [blue]
```

`render_all` only calls `format`. It does not ask which class the formatter belongs to. `UpperFormatter` and `BracketFormatter` behave differently but satisfy the contract the function needs. A new class can join without changing the body of `render_all`.

## Follow the dependency from the call site

In the example, `render_all` receives a formatter as a parameter. The caller constructs `BracketFormatter` and chooses formatting for that invocation. `render_all` only coordinates iteration and joins results. If you add `TitleFormatter` tomorrow, you can write the new class and pass it in without adding a branch to the coordinator. This is Dependency Inversion in this lesson: higher-level code relies on the `format` capability, while the concrete implementation is supplied from outside.

“Never edit old code” is not an absolute goal. If a new requirement changes the contract of `render_all` itself, its implementation and tests should change. Open/Closed concerns anticipated variation at a stable boundary; it cannot promise immunity to every future change. Interfaces for imagined possibilities often make a small program harder to understand.

## An interface does not automatically make a good design

An interface should describe only what its caller actually uses. If `render_all` only needs `format`, do not require dozens of unrelated methods. This reflects **Interface Segregation**: clients depend only on capabilities they need.

Supplying the formatter from outside also separates responsibilities. `render_all` coordinates multiple items; the formatter decides how one item becomes a string. Each part has its own reason to change. When reading this code, identify who creates the formatter, who receives it, and where `format` is actually called.

## Separate reasons to change

Interface Segregation looks from the consumer's side: `render_all` needs only `format`. An interface that also demands `save_to_file` or `connect` makes formatters depend on unrelated operations. Single Responsibility is visible too: a formatter decides how one item becomes a string; `render_all` decides how to process many items and join them. A separator change belongs in the coordinator; a capitalization change belongs in a formatter.

Liskov Substitution adds that a new implementation must keep the interface's promises. If `format` is expected to return a string for every string input, a formatter that sometimes returns `None` breaks `" | ".join(...)`. A matching method name and annotation are not enough. Shared tests for all formatters help preserve behavior.

## When to use less abstraction

With only one formatting behavior and no variation, a function may be enough, and sometimes a direct call is clearest. The Protocol helps here because two implementations exist and `render_all` knows only one capability. A useful abstraction makes the dependency visible and gives new behavior a clear home; counting interfaces is not a quality measure.

Check: passing `UpperFormatter()` instead of `BracketFormatter()` prints `RED | BLUE`. `render_all` stays unchanged because it invokes the same `format` method on the supplied object.
## Variation: add an implementation without editing the consumer

The consumer below knows only `format(text)`. A new formatter can be passed to the same function:

```python
class TitleFormatter:
    def format(self, text):
        return text.title()

def render_all(formatter, items):
    return " | ".join(formatter.format(item) for item in items)

print(render_all(TitleFormatter(), ["red pen", "blue book"]))
```

```text
Red Pen | Blue Book
```

`render_all` gains no branch for `TitleFormatter`; only the caller changes the supplied object. This is the concrete extension boundary in the example, not a promise that every future requirement leaves old code untouched.

## Three mistakes that defeat an interface

**An implementation returns the wrong type.** The method exists, but `join` needs a string per item:

```python
class BadFormatter:
    def format(self, text):
        return None

def render_all(formatter, items):
    return " | ".join(formatter.format(item) for item in items)

print(render_all(BadFormatter(), ["red"]))
```

```text
TypeError: sequence item 0: expected str instance, NoneType found
```

Make the formatter return a string according to the contract. A `-> str` annotation helps readers and a type checker, but an implementation returning `None` at runtime still breaks callers.

**Passing something without the method.** `render_all` needs an object with `format`, not just any value:

```python
def render_all(formatter, items):
    return " | ".join(formatter.format(item) for item in items)

print(render_all(None, ["red"]))
```

```text
AttributeError: 'NoneType' object has no attribute 'format'
```

Use `UpperFormatter()` or another object satisfying the interface. If a CLI may supply `None` because no formatter was chosen, report that at the CLI boundary or select a default formatter before calling the core function.

**Putting style selection inside the consumer.** This branch chain runs but forces a consumer edit for each new style:

```python
def render(text, style):
    if style == "upper":
        return text.upper()
    if style == "bracket":
        return f"[{text}]"
    return "unknown"

print(render("red", "title"))
```

```text
unknown
```

If `"title"` is a required style, add `TitleFormatter` and supply an object to the consumer rather than continually extending the `if` chain. For one or two fixed styles, branches may be sufficient; decide based on the program's real variation point.

## Edge cases and limits

With `items=[]`, `" | ".join(...)` returns an empty string without calling the formatter, so a broken formatter can remain undetected. Test at least one item per implementation. A formatter with mutable state may return different output after multiple calls; state this explicitly if a consumer expects stable output. A small interface alone does not prevent side effects, wrong return types, or wrong exceptions. When formatting has one fixed form, a plain function may be clearer than a Protocol and several classes. An abstraction should address a real variation need.

## Summary

- A consumer receives behavior through an interface instead of constructing a concrete implementation itself.
- A new implementation can extend behavior at a stable boundary.
- An interface should require only the methods its consumer uses.
- Implementations must preserve return types and behavior on which consumers rely.
- Avoid abstractions where a simple function already states the requirement.

The next lesson uses callable objects to keep behavior and state in an instance that can be called like a function.
