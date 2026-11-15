---
schema_version: 1
title: "Managing Attributes with property"
description: "Preserve attribute assignment syntax while validating before storing."
---

# Managing Attributes with property

A stock program might begin with `item.quantity = 2`. Later, another part of the program assigns `item.quantity = -4`. Python permits that assignment when `quantity` is an ordinary instance attribute, but a negative quantity makes later calculations hard to trust. You could remember to validate at every assignment site. That becomes easy to miss as the class is used in several modules. We want to keep simple attribute syntax while sending every assignment through the same rule.

## An attribute can carry a rule

An ordinary instance attribute lets outside code read and assign directly. That is simple and often enough. But if a value must always satisfy a condition, every assignment should pass through the same check. A `property` places that check behind familiar attribute syntax.

Think of a **property** as a gate for an attribute: a read passes through a **getter**, a method that returns a value; a write passes through a **setter**, a method that receives the new value. Outside the class, code still says `item.quantity`. Inside the class, you decide how to read and store it. The flow is:

```text
item.quantity          → getter → self._quantity
item.quantity = value  → setter → check → self._quantity = value
```

This is the object's interface, not two variables named `quantity` and `_quantity` that synchronize themselves. You must make the getter and setter use the same storage.

Start with a getter. `@property` makes a method readable as `item.quantity`, without `()`. With only a getter, outside code cannot assign to that property. To allow validated assignment, add a setter.

## Read the property syntax

The common form puts `@property` above `def quantity(self)`, then `@quantity.setter` above another method named `quantity` with a `value` parameter. The names in the decorators must match. The getter runs when an expression needs the value; the setter runs when an assignment targets that attribute. `self._quantity` holds the actual state. Its leading underscore is a convention that signals an implementation detail. The property object is created in the class body; Python uses it when an instance attribute is accessed.

## One path for every assignment

```python
class Stock:
    def __init__(self, quantity: int):
        self.quantity = quantity

    @property
    def quantity(self) -> int:
        return self._quantity

    @quantity.setter
    def quantity(self, value: int) -> None:
        if value < 0:
            raise ValueError("quantity cannot be negative")
        self._quantity = value

item = Stock(2)
item.quantity = 5
print(item.quantity)
```

```text
5
```

In `__init__`, `self.quantity = quantity` also goes through the setter. Both construction and later changes obey the same rule. The actual value lives in `_quantity`; the leading `_` is a convention marking an implementation detail of the class.

Follow each step. `Stock(2)` creates an instance and calls `__init__` with `quantity=2`. The assignment in `__init__` calls the setter. `2 < 0` is false, so `_quantity` becomes `2`. `item.quantity = 5` calls the setter again and replaces the stored value with `5`. The `print` line calls the getter and receives `5`. There is one place for validation and one place for storage, so construction does not get a separate path. The table separates method calls from state:

| Operation | Method called | `_quantity` afterward |
| --- | --- | ---: |
| `Stock(2)` | `__init__`, then setter | `2` |
| `item.quantity = 5` | setter | `5` |
| `print(item.quantity)` | getter | `5` |

If the setter wrote `self.quantity = value` instead of `self._quantity = value`, it would call itself again and keep recursing. When reading a property, follow the exact attribute names on each side of an assignment.

## Follow reads and writes through a property

A property presents an attribute-shaped interface, but reads and writes take different paths. Reading `item.quantity` calls the getter and uses its return value. Assigning `item.quantity = 5` calls the setter with `5`; the setter decides whether to store it or raise an error. Even `item.quantity += 1` is a read, an addition, and a write through the setter. If the setter rejects the new value before storing it, the previous value remains in place.

Notice that `self.quantity = quantity` inside `Stock.__init__` also goes through the setter. Construction and later updates therefore share one validation rule. This also means a setter must not rely on other attributes that have not been initialized yet. With several related properties, think about the order in which the object establishes its state.

## A computed property

A property is also useful when a value is computed from other attributes. There is no need to store another copy that could become stale:

```python
class Rectangle:
    def __init__(self, width: int, height: int):
        self.width = width
        self.height = height

    @property
    def area(self) -> int:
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

`area` is calculated when read, so it reflects the new width. Use an ordinary attribute until a special rule is needed; move to a property when validation or computation makes the interface clearer.

A second variation returns a boolean instead of a number. It shows how a computed property can answer a question about current state:

```python
class Ticket:
    def __init__(self, used):
        self.used = used

    @property
    def open(self):
        return self.used < 5

ticket = Ticket(4)
print(ticket.open)
ticket.used = 5
print(ticket.open)
```

```text
True
False
```

The getter runs at both `print` calls; its result changes because `used` changes. We need not store a separate `_open` and remember to update it every time `used` changes. Here the property improves the interface: `ticket.open` reads like a question about the ticket's current state.

## Define the invariant and its errors

The rule `quantity >= 0` is an invariant: whenever the object is observed in normal use, its quantity should be valid. A setter is a natural place to protect that rule. It should fail clearly. Comparing a string with `0` raises `TypeError`; if the interface requires integers, you might validate the type explicitly. Converting every input silently can hide bad data. Choose behavior that matches the class's documented contract.

The leading underscore in `_quantity` is a convention, not an access lock. Outside code can still assign `_quantity` and bypass the setter. A property offers a clear public interface; it is not a security boundary. An immutable object requires a broader design for construction and updates.

## Compute or store?

`area` is computed from width and height at read time. If you stored a separate `_area`, every change to either dimension would have to update it. Duplicated state can drift out of sync. Caching may make sense for an expensive computation whose inputs seldom change, but then invalidation becomes part of the design. A multiplication is cheap, so computing it keeps this example simple and correct.

Trace `item.quantity = -1` without running it. When does the setter run? Is `_quantity` changed before the exception? What does `item.quantity` return afterward? Answer by following execution order.

The `value < 0` check happens before `self._quantity = value`. The setter raises `ValueError` without changing storage, so `item.quantity` still returns `5` after the error is handled.

## Three mistakes to recognize

**Mistake 1 — a setter calls itself.** Assigning to the property name inside the setter starts another setter call, which starts another:

```python
class BadStock:
    @property
    def quantity(self):
        return self._quantity

    @quantity.setter
    def quantity(self, value):
        self.quantity = value

item = BadStock()
item.quantity = 2
```

```text
RecursionError: maximum recursion depth exceeded
```

Write to the backing attribute instead of the gate currently running:

```python
    @quantity.setter
    def quantity(self, value):
        self._quantity = value
```

**Mistake 2 — the getter reads without returning.** A method that ends without `return` yields `None`, even though `_quantity` has a value:

```python
class Box:
    def __init__(self):
        self._quantity = 2

    @property
    def quantity(self):
        self._quantity

print(Box().quantity)
```

```text
None
```

Return the value to the caller:

```python
    @property
    def quantity(self):
        return self._quantity
```

**Mistake 3 — calling a property like a method.** After the getter runs, `item.quantity` is already an `int`. Adding `()` tries to call that integer:

```python
class Box:
    @property
    def quantity(self):
        return 2

print(Box().quantity())
```

```text
TypeError: 'int' object is not callable
```

Read the attribute without calling the returned value:

```python
print(Box().quantity)
```

## Boundaries and limits

The example setter accepts quantity `0` because it rejects only negative numbers. Passing `None` or a string makes `value < 0` raise `TypeError`; a contract requiring `int` should validate the type explicitly before comparison. `float('nan')` is a subtler case: it does not compare as less than zero, so a domain requiring finite numbers needs a stronger rule. A costly computed property may repeat work on every read; consider a method name if the operation is not cheap or has a side effect. A property cannot prevent outside code from deliberately changing `_quantity`, and one setter does not make an object fully immutable.

## Keep in mind

- A property preserves attribute syntax while letting a class control reads or writes.
- A getter returns a value; a setter receives a new value and can validate before storage.
- Store data under a different backing name to avoid recursive setter calls.
- Assignment through a property in `__init__` also enters the setter.
- A computed property avoids duplicate state but may do work on each read.

The next lesson looks at special methods. Python also turns ordinary-looking syntax such as `print(obj)` or `obj == other` into method calls on objects.
