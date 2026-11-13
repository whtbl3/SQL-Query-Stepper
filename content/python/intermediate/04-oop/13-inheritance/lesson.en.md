---
schema_version: 1
title: "Inheritance, Overrides, and super"
description: "Reuse a method and extend behavior in a subclass."
---

# Inheritance, Overrides, and super

## A variant changes only part of a rule

An ordinary order multiplies price by quantity; another kind adds a fixed fee. Copying the whole class duplicates the common calculation.

**Inheritance** lets a subclass reuse base behavior and replace selected methods. `class FeeOrder(Order)` defines a subclass with the same total interface but an adjusted result.

```text
FeeOrder.total(price, quantity)
            ↓ super().total(...)
Order's base calculation
            ↓ return subtotal
Add fee 3
            ↓ return fee-order total
```

Defining `total` in the subclass overrides the inherited method. Dispatch selects the appropriate method for the object's class. `super()` continues method lookup through the inheritance resolution order; in this single-base example it reaches `Order.total`.

It does not construct another parent object. The call still serves the current instance.

## Follow one execution

```python
class Order:
    def total(self, price, quantity):
        return price * quantity
class FeeOrder(Order):
    def total(self, price, quantity):
        return super().total(price, quantity) + 3
print(FeeOrder().total(30, 2))
```

```text
63
```

For 30 and 2, super returns 60 first. FeeOrder adds 3 to reach 63. If the shared calculation changes, the super call still gets its result from the common implementation.

## A shared interface avoids caller-side classification

A loop can call `total` on both ordinary and fee orders. Each object selects its behavior while the caller relies on the common interface.

```python
class Order:
    def total(self, price, quantity):
        return price * quantity

class FeeOrder(Order):
    def total(self, price, quantity):
        return super().total(price, quantity) + 3

for order in [Order(), FeeOrder()]:
    print(order.total(30, 2))
```

```text
60
63
```

60 and 63 come from object behavior rather than a class-name conditional in the loop. Substitution remains useful only while subclasses preserve the call and result contract.

## Preserve the base class's contract

Callers expect `total(price, quantity)` to return a number. A subclass may add a fee while keeping that usable interface. Requiring extra mandatory arguments or printing instead of returning would break substitution.

Shared lines do not always justify inheritance. A report using a formatter is not a kind of formatter; composition describes it better. Choose the relationship before the reuse mechanism.

## Avoid calling the override recursively

Calling `self.total(...)` inside the override selects the override again and can recurse indefinitely. `super().total(...)` expresses the intended continuation of lookup.

Multiple inheritance makes lookup more complex than simply “go to the parent.” This project needs no such hierarchy. Shallow structures and clear interfaces are easier to verify.

The fixed fee is an illustrative policy, including its treatment of empty orders. Define the intended rule, then test it. Next, automated tests protect behavior while code changes.
