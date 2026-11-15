---
schema_version: 1
title: "Descriptors and Per-Instance State"
description: "Use __get__ and __set__ to manage an attribute while keeping a separate value for each instance."
---

# Descriptors and Per-Instance State

In the previous lesson, `__getattribute__` and `__setattr__` let a class intercept every attribute read or write. But if several attributes across different classes need the same rule, we do not want to rewrite those hooks each time. A **descriptor** puts the rule in a separate object and attaches that object to a class.

Suppose `Score.points` and `Exam.points` must both reject negative values. A property in each class would repeat the same condition. We want one reusable rule, while Alice's and Ben's scores remain independent. This is where a descriptor helps: one place holds the **rule** and many instances hold their own **values**. Confusing those storage locations can make one person's score appear on another person's object.

## One object manages another object’s attribute

A descriptor defines `__get__`, `__set__`, or both. When placed on a class, the expression `obj.field` may call `descriptor.__get__(obj, type(obj))`, while `obj.field = value` may call `descriptor.__set__(obj, value)`.

The `@property` you learned earlier uses the descriptor protocol supplied by Python. Writing a descriptor yourself lets you reuse a rule across attributes. In return, you must be explicit about where each instance’s value is stored.

The path of `first.width` can be pictured as:

```text
Rectangle.width → one Positive descriptor (shared rule)
first.width     → Positive.__get__(first, Rectangle) → first.__dict__["_width"]
second.width    → Positive.__get__(second, Rectangle) → second.__dict__["_width"]
```

The **descriptor protocol** is the set of methods Python recognizes on an object placed in a class. A **data descriptor** has `__set__` and takes precedence over an instance dictionary entry with the same name during a read. This connects the previous lesson's attribute lookup to this one: client code still uses a dot, while an object on the class controls how access works.

## Recognize the syntax

`__get__(self, instance, owner)` receives the descriptor as `self`, the object being read as `instance`, and its class as `owner`. For class access such as `Rectangle.width`, `instance` is `None`. `__set__(self, instance, value)` receives an instance and a new value. `__set_name__(self, owner, name)` runs when the class is created and tells the descriptor which name it was assigned to. These methods are not three stores of data; `instance.__dict__` in our example holds each object's value.

## Do not store the value on the descriptor itself

The descriptor object attached to a class is normally shared by its instances. If `__set__` merely assigns `self.value = value`, all those instances look at the same value on the descriptor. That is an easy mistake to make.

We can store each value in `instance.__dict__`. `__set_name__` receives the attribute’s name when the class is created, so the descriptor knows which internal key to use:

```python
class Positive:
    def __set_name__(self, owner, name):
        self.storage_name = "_" + name

    def __get__(self, instance, owner):
        if instance is None:
            return self
        return instance.__dict__[self.storage_name]

    def __set__(self, instance, value):
        if value <= 0:
            raise ValueError("value must be positive")
        instance.__dict__[self.storage_name] = value

class Rectangle:
    width = Positive()

    def __init__(self, width):
        self.width = width

first = Rectangle(3)
second = Rectangle(7)
first.width = 5
print(first.width)
print(second.width)
```

```text
5
7
```

`Rectangle.width` is one descriptor object attached to the class. But `_width` is stored in each instance’s `__dict__`. Changing `first.width` to `5` leaves `second.width` at `7`.

Step by step, Python sees `width = Positive()` while creating `Rectangle` and calls `__set_name__` with `"width"`. `Rectangle(3)` calls `__init__`, where `self.width = 3` enters `Positive.__set__`. The method validates and writes `first.__dict__["_width"] = 3`. The second instance uses the same descriptor but writes to a different dictionary. Assigning `first.width = 5` changes only `first`'s dictionary.

| Point in execution | `first.__dict__` | `second.__dict__` |
| --- | --- | --- |
| After both constructors | `{"_width": 3}` | `{"_width": 7}` |
| After `first.width = 5` | `{"_width": 5}` | `{"_width": 7}` |

## Separate the rule from the stored value

A descriptor object lives on the **class**, while the values it manages usually belong to individual **instances**. In the example, one `Positive` object is attached as `Rectangle.width`. Python calls `__set_name__` when creating the class, telling the descriptor that its name is `width`. Each assignment validates a value and stores it in that instance's `__dict__` under `_width`. Thus `first` and `second` have separate storage even though they share the rule. Confusing these two locations accidentally turns per-instance state into shared state.

Trace `first.width = 5`: lookup finds `Positive` on the class and calls `__set__` with `first` and `5`; the method checks the value and updates `_width` in `first`'s dictionary. Reading `second.width` calls `__get__` with `second` and reads from `second`'s dictionary. Nothing stores a width on `Positive` itself. This trace is more useful than memorizing the word “descriptor.”

## Why does `__get__` receive `instance` and `owner`?

Accessing `first.width` passes `first` as `instance`; `owner` is the class where the descriptor was found. Accessing `Rectangle.width` on the class passes `None` as `instance`. In the example, we return the descriptor so access through the class remains meaningful.

A descriptor with `__set__` is a **data descriptor**. On a read, it takes precedence over an entry with the same name in `instance.__dict__`. This is an important exception to the simplified “check the instance first” lookup rule in the preceding lesson. Python uses the descriptor protocol to make methods, `property`, and other features work through dot syntax.

## When should you write a descriptor?

If only one attribute needs validation on assignment, `@property` is often clearer. A descriptor becomes useful when the same rule applies to several attributes or classes. This code is also harder to read: keep `__get__` and `__set__` short, decide where per-instance state lives, and test two instances to catch accidental shared state.

The practice task asks you to write a descriptor for non-negative integers. Two instances will share the descriptor definition while keeping independent values.

## Boundaries of this example

Before the first assignment, reading `first.width` looks for a missing `_width` and raises `KeyError` in this implementation. A library descriptor should choose a suitable `AttributeError` or default instead of leaking an internal storage error. The example also does not check type: comparing a string with `0` raises `TypeError`. That may be acceptable if the contract promises numeric input, but a widely reused descriptor should communicate failures clearly.

`__set_name__` derives a storage key from the field name. If you attach the same descriptor **instance** under two names, the later call may overwrite `storage_name`, causing both fields to use one key. Normally create a separate descriptor instance for each field: `width = Positive()` and `height = Positive()`.

A read-only variation shows that `__get__` is useful without a setter. It returns uppercase through an instance and the descriptor through the class:

```python
class Uppercase:
    def __get__(self, instance, owner):
        if instance is None:
            return self
        return instance.text.upper()

class Label:
    word = Uppercase()

    def __init__(self, text):
        self.text = text

label = Label("hello")
print(label.word)
print(Label.word is Label.__dict__["word"])
```

```text
HELLO
True
```

The second variation places two instances of the same descriptor class on two fields. Each rule object receives its own name during class creation:

```python
class Field:
    def __set_name__(self, owner, name):
        self.key = "_" + name

    def __get__(self, instance, owner):
        return self if instance is None else instance.__dict__[self.key]

    def __set__(self, instance, value):
        instance.__dict__[self.key] = value

class Box:
    width = Field()
    height = Field()

box = Box()
box.width, box.height = 3, 4
print(box.__dict__)
```

```text
{'_width': 3, '_height': 4}
```

`width` and `height` do not share one descriptor instance. If the same `Field()` object were attached under both names, the later `__set_name__` call could overwrite `self.key`.

## Choose the right level of abstraction

A property also uses the descriptor protocol, but keeps its logic beside the class that owns the field. For one special field in one class, a property is usually easier to follow. A descriptor pays off when the same rule truly recurs and needs one implementation. Before reusing it, test access through the class (`Rectangle.width`), two separate instances, invalid values, and a read before assignment. Those four cases exercise the important paths.

With this implementation, `Rectangle.width` returns the descriptor, while `first.width` is `5` and `second.width` is `7`. Assigning a nonpositive value raises `ValueError` before storage; reading an instance that was never assigned raises `KeyError` because `_width` is absent from its `__dict__`.

## Three mistakes to recognize

**Mistake 1 — storing the value on the descriptor.** The shared descriptor lets the second assignment overwrite the first instance's value:

```python
class Shared:
    def __get__(self, instance, owner):
        return self.value

    def __set__(self, instance, value):
        self.value = value

class Seat:
    number = Shared()

first, second = Seat(), Seat()
first.number = 1
second.number = 2
print(first.number)
```

```text
2
```

Store `instance.__dict__["_number"] = value` instead, and read from that instance's dictionary. Both seats then use one rule but do not share one value.

**Mistake 2 — forgetting class access.** For `Row.x`, `instance` is `None`:

```python
class Field:
    def __get__(self, instance, owner):
        return instance.__dict__["_x"]

class Row:
    x = Field()

print(Row.x)
```

```text
AttributeError: 'NoneType' object has no attribute '__dict__'. Did you mean: '__dir__'?
```

Add `if instance is None: return self` before reading the dictionary. Class access then returns the descriptor, while instance access returns its value.

**Mistake 3 — validating after storage.** An exception occurs, but the state is already invalid:

```python
class NonNegative:
    def __set__(self, instance, value):
        instance.__dict__["_points"] = value
        if value < 0:
            raise ValueError("negative")

class Score:
    points = NonNegative()

score = Score()
score.points = 3
try:
    score.points = -1
except ValueError:
    pass
print(score.__dict__["_points"])
```

```text
-1
```

Move `if value < 0: raise ValueError(...)` *before* the dictionary assignment. A rejected assignment will then leave the old value intact.

## Keep in mind

- A descriptor puts the rule on the class; each object's value should live on the instance.
- `__get__` receives `instance=None` when accessed through the class.
- `__set_name__` informs the descriptor of its field name at class creation.
- A data descriptor has `__set__` and takes precedence during attribute lookup.
- Validate before storage so an exception does not leave invalid state behind.

The next lesson uses special methods for `repr` and equality. Once more, Python syntax invokes class-defined methods; this time `print` and `==` do so instead of the dot.
