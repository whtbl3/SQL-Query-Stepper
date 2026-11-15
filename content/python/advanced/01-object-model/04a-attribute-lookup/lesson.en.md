---
schema_version: 1
title: "Attribute Lookup and Interception"
description: "Trace attribute lookup and distinguish __getattr__, __getattribute__, and __setattr__."
---

# Attribute Lookup and Interception

You have read `item.name` and called `item.summary()`. The dot looks simple, but Python must decide where to find the attribute. Understanding this process explains why two instances can see the same class attribute and why an instance can hide it with its own attribute.

Imagine an object that manages flags such as `flag_dark` and `flag_beta`. Flag names may appear while the program runs, so you cannot declare a separate property for every one in advance. If the caller reads them with a dot, the object needs to find a stored flag, provide a fallback for a missing one, and save a new flag. Those are different paths. Before writing a hook, understand Python's default attribute search; otherwise a broad hook can make even the object's internal attributes inaccessible.

## A model of one attribute read

**Attribute lookup** is Python's search for the value of `obj.name`. This simplified flow places the hooks in order. A data descriptor such as a property has its own precedence, which the next lesson examines:

```text
read obj.name → __getattribute__ → ordinary lookup
                                  ↳ on AttributeError: __getattr__
write obj.name = value → __setattr__
```

`__getattribute__` receives *every* read. `__getattr__` is asked only after the earlier path reports a missing attribute. `__setattr__` receives *every* assignment. Python's syntax calls these methods; normal client code does not call them directly. Their wide reach means a mistake in one hook can affect ordinary attributes too.

## Syntax of the three hooks

Inside the class, `def __getattribute__(self, name)` receives the requested attribute name, `def __getattr__(self, name)` handles a missing name, and `def __setattr__(self, name, value)` receives an assignment. `name` is a string such as `"flag_dark"`, not the flag's value. To delegate a read to the base behavior, call `object.__getattribute__(self, name)`; to store directly without re-entering the hook, call `object.__setattr__(self, name, value)`. `raise AttributeError(name)` deliberately signals that an attribute is absent.

## Finding attributes on instances and classes

For an ordinary attribute, Python checks the instance first. If it is not there, lookup continues on the class and then its parent classes in their lookup order. Methods are also found through classes; when accessed on an instance, they are bound so that the instance becomes `self` in the call.

```python
class Label:
    color = "blue"

first = Label()
second = Label()
first.color = "red"
print(first.color)
print(second.color)
print(Label.color)
```

```text
red
blue
blue
```

The assignment `first.color = "red"` creates an attribute on `first`. It does not change `Label.color`, so `second` still reads the value from the class. This is ordinary lookup; no interception hook has been added yet.

Line by line, Python creates two instances that initially see the class attribute `color`. Assigning through `first` puts `"red"` on that instance. The next three reads stop at different places: `first` has its own entry, `second` must search the class, and `Label.color` begins at the class. None of these operations modifies the class attribute.

| Expression | Where `color` is found | Value |
| --- | --- | --- |
| `first.color` | `first` | `"red"` |
| `second.color` | `Label` | `"blue"` |
| `Label.color` | `Label` | `"blue"` |

## `__getattr__`: only after ordinary lookup fails

If Python cannot find an attribute, it calls `__getattr__(self, name)` when the class defines it. We may return a fallback value, but should raise `AttributeError` for names that are genuinely unsupported.

```python
class Label:
    def __init__(self, text):
        self.text = text

    def __getattr__(self, name):
        if name == "short":
            return self.text[:3]
        raise AttributeError(name)

label = Label("Python")
print(label.text)
print(label.short)
```

```text
Python
Pyt
```

`text` already exists, so Python does not ask `__getattr__` for it. `short` is missing, so the method computes it from `text`. Returning a value for every name could hide a misspelled attribute.

## `__getattribute__`: on every read

`__getattribute__(self, name)` is at the start of every attribute read, even when the attribute exists. That makes it more powerful than `__getattr__`, but also makes recursion easy to introduce. If you write `self.value` inside `__getattribute__`, that read calls `__getattribute__` again, and the cycle repeats.

Use `object.__getattribute__(self, name)` to continue lookup without calling your hook again:

```python
class Number:
    def __init__(self, value):
        self.value = value

    def __getattribute__(self, name):
        if name == "double":
            value = object.__getattribute__(self, "value")
            return value * 2
        return object.__getattribute__(self, name)

number = Number(7)
print(number.value)
print(number.double)
```

```text
7
14
```

A read of `number.double` is handled directly in the hook. For `number.value`, the hook delegates to ordinary lookup. `__getattr__` may still run afterward if `__getattribute__` raises `AttributeError`.

## `__setattr__`: on every assignment

When code assigns `obj.name = value`, Python calls `__setattr__(self, name, value)` if the class defines it. This also happens in `__init__`. To store the attribute without calling the same hook again, use `object.__setattr__`.

```python
class Volume:
    def __setattr__(self, name, value):
        if name == "level" and not 0 <= value <= 100:
            raise ValueError("level must be between 0 and 100")
        object.__setattr__(self, name, value)

volume = Volume()
volume.level = 25
print(volume.level)
```

```text
25
```

For a known attribute such as `level`, `@property` is often simpler. The hooks in this lesson are useful when a rule applies to many names or an object must delegate names it cannot know in advance.

## Assemble the lookup path

“Instance first, then class” is a useful starting rule, but it is incomplete. A **data descriptor** on the class, such as a property, can take precedence over an entry with the same name in `instance.__dict__`. Otherwise Python checks the instance entry and then a non-data descriptor or ordinary value on the class. If normal lookup raises `AttributeError`, `__getattr__` can provide a fallback. This order explains why `first.color` can shadow a plain class attribute while assignment to a property goes through its setter.

`__getattribute__` sits at the start of every dotted read, including reads inside the object's own methods. If a logging hook reads `self.log`, that read re-enters the hook and can recurse. `object.__getattribute__` in the example invokes the base behavior directly. Similarly, `object.__setattr__` stores a value without re-entering the assignment hook. When overriding these low-level hooks, treat every `self.something` as a possible call back into the hook.

## Preserve accurate errors

`__getattr__` should compute only names it actually supports. For others, `raise AttributeError(name)` preserves the signal that the attribute is absent. Built-ins such as `hasattr()` rely on that signal. If you return `None` for every unknown name, even a typo may appear to exist. Conversely, an `AttributeError` raised inside a property can also lead to `__getattr__`; avoid using that exception for unrelated domain failures.

`__setattr__` has a wider reach than a setter for one field. It sees initialization, valid assignments, and assignments to other names. An overly broad rule can make a class difficult to extend because a new internal attribute is unexpectedly blocked. If the requirement concerns only `level`, a property usually states it more precisely. A general hook is suitable when many names share a rule or an object acts as a proxy.

A short variation shows that `hasattr()` depends on `AttributeError`. `status` has a fallback; `missing` is reported as truly absent:

```python
class Record:
    def __getattr__(self, name):
        if name == "status":
            return "pending"
        raise AttributeError(name)

record = Record()
print(record.status)
print(hasattr(record, "missing"))
```

```text
pending
False
```

`hasattr()` tries an attribute read and returns `False` only when it receives `AttributeError`. A fallback for *every* name does more than provide default values; it changes the answer to “does this attribute exist?”

## Three mistakes when writing hooks

**Mistake 1 — `__getattr__` returns a value for a typo.** The code runs, but `hasattr` answers differently from what the author intended:

```python
class Record:
    def __getattr__(self, name):
        return None

print(hasattr(Record(), "sttaus"))
```

```text
True
```

If only `status` is supported, return a value for that name and `raise AttributeError(name)` for the others. The correction exposes a typo instead of silently making it look like a real attribute.

**Mistake 2 — reading `self.value` in `__getattribute__`.** The inner read enters the same hook again:

```python
class Number:
    def __getattribute__(self, name):
        return self.value

print(Number().value)
```

```text
RecursionError: maximum recursion depth exceeded
```

The correction is `return object.__getattribute__(self, name)`, with special logic only for names that need interception. `getattr(self, name)` is not a way around recursion here; it also re-enters attribute lookup.

**Mistake 3 — assigning `self.name` inside `__setattr__`.** Every assignment starts another assignment:

```python
class Box:
    def __setattr__(self, name, value):
        self.name = value

Box().size = 3
```

```text
RecursionError: maximum recursion depth exceeded
```

Use `object.__setattr__(self, name, value)` to store directly. If only one field has a special rule, a property is usually shorter and safer than overriding all assignments.

## Boundaries and limits

A name beginning with `_`, such as `_flags`, also passes through a hook; the naming convention does not exempt it. `None` may be a legitimate attribute value, so it cannot stand for “not found”; use `AttributeError`. When a class has a property, data descriptor lookup may precede an entry in the instance's `__dict__`; “instance first, class second” is only an opening approximation. A proxy that accepts all names must decide which names it handles itself, or it may hide misspellings. For a single field requiring validation, a property is easier to read than three general hooks.

Predict the lookup path for `first.color`, `second.color`, `Label.color`, and `label.short`. Where does each search stop? Being able to name the distinct paths prepares you for the descriptor lesson.

In the first snippet, `first.color` stops at the instance; `second.color` and `Label.color` use the class attribute. In the later, separate `Label` definition, `label.short` is absent and falls through to `__getattr__`, which computes `"Pyt"`. The snippets use separate definitions of `Label`.

## Keep in mind

- `__getattribute__` begins every instance attribute read.
- `__getattr__` is a fallback after lookup raises `AttributeError`.
- `__setattr__` receives assignments even inside `__init__`.
- Use `object` methods to delegate without calling your hook again.
- A property is often clearer when the rule concerns one fixed field.

The next lesson examines descriptors, the mechanism behind properties and many library-provided attributes. You will see why an attribute on a class sometimes takes priority over a same-named instance entry.
