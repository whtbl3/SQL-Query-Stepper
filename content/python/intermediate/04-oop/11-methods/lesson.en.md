---
schema_version: 1
title: "Attributes, self, and Methods"
description: "Initialize attributes and calculate a result for the current instance."
---

# Attributes, self, and Methods

## Create an order in a usable state

An empty class allows callers to forget to set the price. Requiring every caller to repeat setup is fragile. Construction should consistently establish the essential state.

`__init__` initializes state during normal object creation. In `Order(30)`, the supplied price is stored as `self.price`. It does not return the newly created object itself; think of it as preparing the object being created.

```text
Order(30)
    ↓
New object is initialized
self refers to that object
self.price receives 30
    ↓
order refers to the prepared object
```

A **method** is a function defined in a class that can be called through an object. `order.total(2)` supplies `order` as `self` and 2 as `quantity`. `self` is the conventional name for the object receiving the operation.

The caller need not resupply price every time. Price belongs to the order's state; quantity is an input to this calculation in the example's design.

## Follow one execution

```python
class Order:
    def __init__(self, price):
        self.price = price

    def total(self, quantity):
        return self.price * quantity

order = Order(30)
print(order.total(2))
```

```text
60
```

Order(30) initializes price before the rest of the program uses the object. In order.total(2), self is order and quantity is 2. The method reads 30 from self.price and returns 60.

## One method reads each receiver's state

A method does not inherently share one price among instances. `self` identifies the receiver. Keep quantity fixed and vary per-order prices to expose that relationship.

```python
class Order:
    def __init__(self, price):
        self.price = price

    def total(self, quantity):
        return self.price * quantity

first = Order(30)
second = Order(25)
print(first.total(2))
print(second.total(2))
```

```text
60
50
```

The same method code produces 60 and 50 from different receivers. Separate functions or a global price are unnecessary when instance state supplies the difference.

## Attributes and local names have different lifetimes

`quantity` is local to a method call. `self.price` belongs to the object and remains available to later calls. Writing only `price = price` in `__init__` would reassign a local name without storing an attribute. `self.` makes the intended owner explicit.

`total` returns rather than prints, allowing the same calculation to support a display, JSON report, or test. Object-oriented code still benefits from separating calculation and presentation.

## Per-instance data

Attributes assigned through `self` in `__init__` commonly hold instance-specific state. A mutable list placed directly in the class body may instead be shared. Create each order's row list during that order's initialization when independence is required.

A leading underscore, as in `_price`, signals an internal convention rather than a security lock. Advanced uses properties for controlled assignment.

An object need not perform every task itself. Next, composition lets a report delegate formatting to another object.
