---
schema_version: 1
title: "Managing Attributes with property"
description: "Preserve attribute assignment syntax while validating before storing."
---

# Managing Attributes with property

## A public attribute may need a rule

An order should not have a negative quantity. Initialization checks help at creation, but later assignment can violate the rule. Requiring every caller to validate scatters responsibility.

A **property** keeps ordinary attribute access while routing reads and writes through methods.

```text
order.quantity = new value
             ↓
           setter
        ├─ invalid → raise, preserve old value
        └─ valid → store _quantity

read order.quantity → getter → read _quantity
```

`@property` defines the getter, while `@quantity.setter` adds assignment handling. This uses decorator syntax; the decorator chapter explains the underlying mechanism later.

`_quantity` stores internal state by convention. A different backing name avoids recursively calling the property from its own accessor.

## Follow one execution

```python
class Order:
    def __init__(self, quantity):
        self.quantity = quantity

    @property
    def quantity(self):
        return self._quantity

    @quantity.setter
    def quantity(self, value):
        if value < 0:
            raise ValueError("negative quantity")
        self._quantity = value

order = Order(2)
try:
    order.quantity = -1
except ValueError:
    print(order.quantity)
```

```text
2
```

Order(2) assigns through the setter and stores 2. Assigning -1 raises before touching _quantity. The except block reads the stored value and still finds 2.

## A property can expose a derived value

A total can be calculated from price and quantity on access rather than stored separately. Omitting a setter avoids a competing assignment path for the derived result.

```python
class Order:
    def __init__(self, price, quantity):
        self.price = price
        self.quantity = quantity

    @property
    def total(self):
        return self.price * self.quantity

order = Order(30, 2)
print(order.total)
order.quantity = 3
print(order.total)
```

```text
60
90
```

Changing quantity makes the next read return 90 instead of 60, without synchronizing a stored total. This small calculation suits attribute access; slow or external work should usually be more explicit.

## Creation and updates follow one rule

`self.quantity = quantity` in `__init__` uses the setter too. Validation is not duplicated. Because checking occurs before storage, rejecting -1 preserves the previous value 2 shown by the example.

The sample validates only nonnegativity. A requirement for integer quantities needs an additional explicit policy. Properties do not infer business constraints beyond their implementation.

## When a property clarifies the interface

Properties suit values callers should still regard as attributes, including checked updates and simple derived values. Slow network operations or substantial side effects are usually clearer as explicit methods.

Without a setter, ordinary assignment to the property is rejected. That creates a read-only interface, not full object immutability or a security barrier around underscore names.

Properties can change internal storage while preserving external access. Preserve behavior and error meaning as well. Next, special methods integrate a type with operations such as `repr` and `==`.
