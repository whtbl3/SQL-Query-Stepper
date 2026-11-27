---
schema_version: 1
title: "Properties and Setters"
description: "Compute an attribute on read and validate a value on every assignment."
---

# Properties and Setters

## When an attribute needs a rule

With an ordinary instance attribute, `item.value = new_value` changes the value directly. The syntax is easy to read, but a class may need to validate an assignment first. In another case, a value can be computed from existing attributes, so storing a second copy risks the two values drifting apart.

A **property** lets a class run code when someone reads or assigns an attribute, while callers still write `item.value`, not `item.value()`.

## Compute a value when it is read

```python
class Percentage:
    def __init__(self, value):
        self.value = value

    @property
    def fraction(self):
        return self.value / 100

rate = Percentage(25)
print(rate.fraction)
rate.value = 40
print(rate.fraction)
```

```text
0.25
0.4
```

`fraction` is not stored separately. Each read of `rate.fraction` runs the method under `@property` and computes from `rate.value`. With only a getter, assignment to `rate.fraction` is rejected.

## Validate every assignment with a setter

We can provide a getter and setter for the same name. The stored value lives in `_value`; the leading underscore marks it as internal by convention.

```python
class Percentage:
    def __init__(self, value):
        self.value = value

    @property
    def value(self):
        return self._value

    @value.setter
    def value(self, new_value):
        if not 0 <= new_value <= 100:
            raise ValueError("value must be between 0 and 100")
        self._value = new_value

rate = Percentage(25)
rate.value = 40
print(rate.value)
```

```text
40
```

`self.value = value` in `__init__` also goes through the setter. Invalid data is rejected at creation, not only on later changes. Inside the setter we assign to `self._value`; assigning to `self.value` again would call the setter recursively.

## Not every attribute needs a property

An ordinary attribute is a good starting point. When a computed value or an assignment rule becomes necessary, a property adds that rule while callers continue to use `item.value`. Decide which data is stored and which is computed on each read.

## A property participates in attribute lookup

Outside the class, `rate.fraction` looks like reading a stored value. But `@property` turns method `fraction` into a descriptor that Python calls on attribute access. Because the calculation runs each time, changing `rate.value` from 25 to 40 changes `rate.fraction` from 0.25 to 0.4 without synchronizing two fields. Storing `value` and `fraction` separately creates a difficult question: if one changes and the other does not, which is correct? A derived value should usually have one source of truth.

A setter also participates in assignment. In `__init__`, `self.value = value` calls the setter, so construction checks the initial value. Later, `rate.value = 40` passes through the same rule. The setter stores into `self._value` to avoid calling itself. If it wrote `self.value = new_value`, that assignment would invoke the setter again and keep repeating until a recursion error appeared. The underscore does not prevent anyone from reading `_value`; it signals an internal detail, while `value` is the interface the class wants others to use.

## A rule must apply at every entry point

Suppose you check the value only in `__init__` and then let callers assign `rate.value = 200` freely. The object is valid at creation but invalid after an update. A property helps when the rule “value is between 0 and 100” must hold for every assignment. If a value is wrong, the setter raises `ValueError` before changing `_value`, so the old value remains. For example, `rate.value = -1` fails and a later read of `rate.value` still sees 40 because the line storing the new value did not run.

Do not use a property to hide an expensive operation or a surprising side effect. Readers generally expect `item.value` to be a fairly simple access; if it loads a file or calls a network service, a clearly named method better communicates the cost. A property is also unnecessary for a public field with no special rule. Start with an ordinary attribute, then add a getter or setter when you have a real invariant or a value derived from other state. That keeps simple caller syntax paired with predictable behavior.
## Variation: a value derived from two attributes

A property can combine several data sources without storing a second result. When a source changes, the next read calculates again:

```python
class Rectangle:
    def __init__(self, width, height):
        self.width = width
        self.height = height

    @property
    def area(self):
        return self.width * self.height

shape = Rectangle(3, 4)
print(shape.area)
shape.width = 5
print(shape.area)
```

```text
12
20
```

`area` has no separate storage in the instance. Both reads call the same getter but observe a different `width`. If the calculation is expensive or the result must be fixed at one moment, a method or an explicit cache rule may be a better design.

## Variation: a setter retains the previous value on rejection

A setter should validate before assigning. If it raises `ValueError`, the previous state remains:

```python
class Percentage:
    def __init__(self, value):
        self.value = value

    @property
    def value(self):
        return self._value

    @value.setter
    def value(self, new_value):
        if not 0 <= new_value <= 100:
            raise ValueError("out of range")
        self._value = new_value

rate = Percentage(25)
try:
    rate.value = 120
except ValueError as error:
    print(error)
print(rate.value)
```

```text
out of range
25
```

`__init__` invokes the setter during construction. Assignment of `120` later uses it too, but stops at `raise` before touching `_value`. Keeping validation before storage protects the “0 to 100” invariant when an assignment fails.

## Three common mistakes

**Assigning the same property inside its setter.** Each assignment calls the setter again, causing recursion:

```python
class Box:
    @property
    def size(self):
        return self._size

    @size.setter
    def size(self, value):
        self.size = value

box = Box()
box.size = 2
```

```text
RecursionError: maximum recursion depth exceeded
```

Change the setter's assignment to `self._size = value`. The getter reads `_size`, while the setter controls public assignment to `size`.

**Assigning a property that has only a getter.** `fraction` in the first example is computed and has no setter:

```python
class Percentage:
    @property
    def fraction(self):
        return 0.25

rate = Percentage()
rate.fraction = 0.5
```

```text
AttributeError: property 'fraction' of 'Percentage' object has no setter
```

To change `fraction`, change the source data used by its getter or design a matching setter. Avoid keeping two independent values that you must continually synchronize.

**Letting invalid data in through another path.** In the setter example, `rate._value = 200` bypasses validation because `_value` is an ordinary attribute. The code runs but breaks the invariant. The underscore is a convention for class users, not a security mechanism. Keep internal assignments within the class and direct callers to `rate.value`.

## Edge cases and limits

With the condition `0 <= value <= 100`, both `0` and `100` are valid because the comparisons are inclusive. `None` causes `TypeError` during comparison before a custom `ValueError` message can be raised. If `None` can arrive from input, check the type or provide a separate message before comparison. `float("nan")` also falls outside the range under ordinary comparison, but a short expression cannot replace every validation rule. A property getter runs on every read, so avoid hiding I/O or surprising state changes inside it.

## Summary

- `@property` computes a value when read through attribute syntax.
- `@name.setter` runs on assignment to that property, including assignment inside `__init__`.
- Validate before storing into a backing attribute to preserve invariants.
- A getter without a setter is read-only through that property name.
- Use a clearly named method for expensive operations or noticeable side effects.

The next lesson returns to combining objects: composition lets one object hold and use another instead of placing all state in one class.
