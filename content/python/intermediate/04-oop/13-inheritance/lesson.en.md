---
schema_version: 1
title: "Inheritance, Overrides, and super"
description: "Reuse a method and extend behavior in a subclass."
---

# Inheritance, Overrides, and super

**Inheritance** lets a subclass receive behavior from a parent class. When it needs different behavior for a method, the subclass can **override** it. Python looks on the instance's class first, then continues through the inheritance tree when necessary.

## Keep the shared part, change the variation

Python provides `isinstance(value, Message)` to ask whether an object belongs to `Message` or a subclass. It helps at a boundary that must reject invalid types, but should not replace every polymorphic call with a series of type checks. If both classes honor the `display()` contract, calling the method is enough; lookup chooses each object's implementation.

```python
class Message:
    def __init__(self, text):
        self.text = text

    def display(self):
        return self.text

class LoudMessage(Message):
    def display(self):
        return super().display().upper()

messages = [Message("hello"), LoudMessage("hello")]
for message in messages:
    print(message.display())
```

```text
hello
HELLO
```

`LoudMessage` inherits `__init__` and still accepts `text`. It overrides `display()`. `super().display()` calls the parent's behavior, and the subclass uppercases the result. The same call, `message.display()`, follows the type of each instance; this is **polymorphism**.

## A subclass must keep its promise

Inheritance is not merely a way to reuse a few lines. If callers expect every `Message` to have a `display()` that returns a string, a `LoudMessage.display()` that unexpectedly raises an error or returns a list breaks that promise. **Liskov Substitution** asks whether the subclass can be used where the parent is expected while preserving important behavior.

A custom exception is also a subclass: it inherits from `Exception` or a more suitable exception type and can be raised and caught through that type relationship. Advanced lessons will examine method lookup and more complex inheritance relationships. For now, send two instances through the same call and predict which method Python finds.

## Method lookup follows the instance's type

In the example's `for` loop, `message` refers first to a `Message` and then to a `LoudMessage`. The syntax `message.display()` stays the same, but Python looks at each object's actual type to find the method. For `Message`, it uses `Message.display`; for `LoudMessage`, the subclass override is chosen first. `super().display()` inside the override continues method lookup according to the method resolution order, then `upper()` transforms the result. This differs from hardcoding `Message.display(self)`: `super()` respects Python's lookup order, especially in more complex inheritance structures.

The subclass inherits `__init__` because it defines no constructor of its own. If a subclass adds state and defines a new `__init__`, it must still prepare state needed by inherited methods, often with `super().__init__(...)`. Forgetting that can leave `self.text` absent when `display()` reads it, raising `AttributeError`. Inheritance shares a promise about state and behavior, not merely a few lines of code. A valid subclass must preserve what callers reasonably expect from the base class.

## Test the “is a” relationship

`LoudMessage` is a kind of `Message`: it still has text and `display()` returns a string, but the presentation changes. A formatter held by `Report` is not a kind of `Report`; composition describes that relation. Before choosing inheritance, try using a subclass instance where code already accepts the base class's interface. If that code needs many `isinstance` checks or the subclass makes old methods meaningless, the “is a” relationship may be forced.

Liskov Substitution does not require every subclass output to match the base class exactly; override is where behavior may differ. It requires that the expectations relied on by callers remain true. If callers rely on `display()` returning a string, a subclass returning a list breaks the contract; one returning an uppercase string preserves it. In the example's list of two messages, the first line is `hello` because the base class returns the text unchanged, and the second is `HELLO` because the subclass calls the base behavior and transforms it. The prediction follows each object's type, not the loop variable's name.
## Variation: a subclass adds state

A subclass can keep parent methods while needing its own attribute. Call `super().__init__(...)` to prepare the state inherited methods still use:

```python
class Message:
    def __init__(self, text):
        self.text = text

    def display(self):
        return self.text

class TaggedMessage(Message):
    def __init__(self, text, tag):
        super().__init__(text)
        self.tag = tag

    def display(self):
        return f"[{self.tag}] {super().display()}"

print(TaggedMessage("hello", "INFO").display())
```

```text
[INFO] hello
```

`super().__init__(text)` establishes `self.text` before the subclass sets `self.tag`. `super().display()` retrieves the text under the parent rule, then the subclass adds a tag. `super()` does not create a separate parent instance; it continues method lookup for the **same instance**.

## Variation: one interface for several types

A function accepting a `Message` can also work with a subclass without branching on type:

```python
class Message:
    def display(self):
        return "normal"

class LoudMessage(Message):
    def display(self):
        return "LOUD"

def show(message):
    print(message.display())

show(Message())
show(LoudMessage())
```

```text
normal
LOUD
```

`show` does not need `isinstance` because both objects honor the promise that `display()` returns a string. This is polymorphism at the call site: one call, with implementation selected from the object's actual type.

## Three common mistakes

**Forgetting to initialize parent state.** An inherited method needs `text`, but the new constructor never sets it:

```python
class Message:
    def __init__(self, text):
        self.text = text

    def display(self):
        return self.text

class TaggedMessage(Message):
    def __init__(self, text, tag):
        self.tag = tag

print(TaggedMessage("hello", "INFO").display())
```

```text
AttributeError: 'TaggedMessage' object has no attribute 'text'
```

Call `super().__init__(text)` in the subclass constructor. Every invariant relied on by a parent method must still hold for the subclass instance.

**Calling the same method through `self` inside an override.** `self.display()` inside the subclass's `display()` finds that override again, not the parent method:

```python
class Message:
    def display(self):
        return "hello"

class LoudMessage(Message):
    def display(self):
        return self.display().upper()

print(LoudMessage().display())
```

```text
RecursionError: maximum recursion depth exceeded
```

Use `super().display().upper()` instead. `super()` moves lookup to the next implementation in the inheritance order.

**Breaking the return contract.** An override that returns a list instead of a string runs, but a caller concatenating strings fails:

```python
class Message:
    def display(self):
        return "hello"

class ListMessage(Message):
    def display(self):
        return ["hello"]

print("Message: " + ListMessage().display())
```

```text
TypeError: can only concatenate str (not "list") to str
```

Make the override return a string. A subclass may change the content while preserving what callers of the parent have reason to expect.

## Edge cases and limits

A subclass that does not override a method uses the parent implementation. An override replaces only the method with the same name; other methods remain inherited. If `super()` cannot find a suitable next implementation, you get `AttributeError`. With several parent classes, method resolution order is more involved than this simple parent–child chain; the Advanced part explores it. Inheritance is not automatically suitable just because two classes share some lines. If an object merely **has** a formatter or collaborator, composition often describes the relationship better.

## Summary

- Inheritance says a subclass is a kind of parent class and receives its behavior.
- An override replaces a subclass method; lookup chooses based on the instance's type.
- `super()` continues to the parent implementation on the same instance.
- A subclass constructor must preserve state that inherited methods need.
- A subclass should honor return contracts on which parent callers rely.

The next lesson examines `repr`, `str`, equality, and hash: rules by which objects define their own display and value comparison.
