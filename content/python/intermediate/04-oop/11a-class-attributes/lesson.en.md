---
schema_version: 1
title: "Instance Attributes and Class Attributes"
description: "Distinguish per-instance data from data stored on the class."
---

# Instance Attributes and Class Attributes

## Where is the data stored?

In the previous lesson, `self.price` was created in `__init__`. Each instance keeps its own `price`. That is an **instance attribute**. An attribute written directly in the class body belongs to the **class**. Instances can read it through their own names, but the initial value lives in one place.

This distinction is easy to miss because `badge.name` and `badge.prefix` both use a dot. What differs is where Python finds the value.

## Follow two instances

```python
class Badge:
    prefix = "MEM"
    issued = 0

    def __init__(self, name):
        self.name = name
        Badge.issued += 1

    def label(self):
        return f"{self.prefix}-{self.name}"

first = Badge("Ada")
second = Badge("Ben")
print(Badge.issued, first.label(), second.label())
```

```text
2 MEM-Ada MEM-Ben
```

`name` is assigned through `self`, so `first.name` and `second.name` are independent. `prefix` and `issued` are written in the class body. Creating each `Badge` increments `Badge.issued`; after two creations, the class counter is 2.

## Read through an instance, assign on an instance

When reading `first.prefix`, Python looks on `first` first. It finds no such instance attribute, so it looks on `Badge` and gets `"MEM"`. But assigning `first.prefix = "VIP"` creates a new instance attribute on `first`:

```python
first.prefix = "VIP"
print(first.label(), second.label(), Badge.prefix)
```

```text
VIP-Ada MEM-Ben MEM
```

The class attribute remains `"MEM"`. The new instance attribute **shadows** it when you read through `first`. To change a shared value, assign through the class name.

Be especially careful when a class attribute is a mutable list or dict: instances will see the same object. If each instance needs its own collection, create it in `__init__` through `self`.

## Choose the right home

State belonging to one object goes on the instance. A shared default or counter can live on the class. When reading an assignment, look before the dot: `self.x` attaches an attribute to an instance, while `Badge.x` attaches it to the class.

## Attribute lookup has two common locations

When reading `item.category`, Python checks the instance before looking on the class. A class attribute supplies a shared default visible to instances. If the instance has no attribute of that name, reading through the instance still returns the class value; that does not prove the value is stored separately on the instance. `Item.category` explicitly reads from the class. Ordinary assignment `item.category = "Special"` creates an instance attribute that shadows the class attribute; it does not change `Item.category`. By contrast, `Item.category = "General"` changes the shared value seen by instances that have not shadowed it.

You can inspect storage with `item.__dict__` for an ordinary instance and `Item.__dict__` for the class, but not every object has `__dict__`: classes using `__slots__` store attributes differently. The point is not to memorize internals but to identify where assignment goes. If two instances initially read `category`, then one assigns another value, the other still reads the class attribute. If the class later changes its shared value, the shadowing instance keeps its own value. This follows directly from lookup order.

## A mutable class attribute needs intention

A list placed on a class is shared by instances that do not shadow it. If you write `items = []` in the class and call `first.items.append("A")`, `append` changes the shared list; `second.items` sees `"A"`. That differs from `first.items = ["A"]`: this assignment creates an instance attribute rather than changing the common list. Dotted syntax appears in both, but an operation on an object and an attribute assignment have different effects, as in the scope lesson. A collection belonging to each instance should be created in `__init__` with `self.items = []`.

A class attribute suits a constant or genuinely shared information, such as a default label. A counter of all instances may also belong there, but updates must identify which class owns the count, particularly with inheritance. A title for each `Book` belongs on the instance because each object has its own value. To check the lesson's example, after `first.category = "Special"`, `Item.category` remains the old shared value; the assignment targeted `first`, not the class.
## Variation: change the default on the class

If you change a class attribute, instances without their own attribute of the same name read the new value. An instance that has shadowed it keeps its own value:

```python
class Badge:
    prefix = "MEM"

first = Badge()
second = Badge()
first.prefix = "VIP"
Badge.prefix = "NEW"
print(first.prefix, second.prefix, Badge.prefix)
```

```text
VIP NEW NEW
```

Reading `first.prefix` stops at the instance because it has `VIP`. Reading `second.prefix` finds nothing on that instance, so it looks on the class and gets `NEW`. Assigning `Badge.prefix = ...` replaces the class value; it does not delete `first`'s own attribute. Picture two separate storage locations rather than assuming one assignment changes every instance.

## Variation: inspect where data is stored

For an ordinary instance, `vars(object)` returns a dict of assigned instance attributes. A value readable through the instance can still be absent from this dict:

```python
class Badge:
    prefix = "MEM"

item = Badge()
item.name = "Ada"
print(vars(item))
print(item.prefix)
```

```text
{'name': 'Ada'}
MEM
```

`prefix` is found on the class, so `vars(item)` contains only `name`. This is an inspection tool for learning, not a promise that every Python object stores attributes in a dict. A class using `__slots__` can store them differently.

## Three common mistakes

**Putting a private collection on the class.** `append` mutates the shared list itself. This result often surprises beginners:

```python
class Cart:
    items = []

first = Cart()
second = Cart()
first.items.append("book")
print(second.items)
```

```text
['book']
```

If each cart needs its own items, define `def __init__(self): self.items = []`. Each `Cart()` call then creates a new list. Do not confuse `first.items.append(...)` with `first.items = [...]`: the method call mutates the existing list, whereas assignment puts an attribute on `first`.

**Incrementing a counter through `self`.** `self.issued += 1` reads the class attribute and assigns the result on the instance. It does not increment the shared counter:

```python
class Badge:
    issued = 0

    def __init__(self):
        self.issued += 1

first = Badge()
second = Badge()
print(Badge.issued, first.issued, second.issued)
```

```text
0 1 1
```

Use `Badge.issued += 1` for a total instance count. The output `0 1 1` raises no exception but fails the shared counter requirement. Check both the class and two instances.

**Reading an attribute that exists nowhere.** Python looks on the instance and then the class. If both lack the name, a read fails:

```python
class Badge:
    prefix = "MEM"

item = Badge()
print(item.name)
```

```text
AttributeError: 'Badge' object has no attribute 'name'
```

Assign `self.name` in `__init__` before using it. A class attribute named `prefix` does not make other attributes appear automatically.

## Edge cases and design decisions

A string or integer class attribute often serves as a shared default because those values are immutable. If you change the default for future instances, assign it on the class. Existing instances that have not shadowed the name see the change too. If you want to freeze the default at construction, copy the value into `self.prefix` in `__init__` instead of only reading it from the class. With `None`, decide whether it is a valid default or a signal for missing data. If the class attribute is a list, dict, or set, mutation affects every instance still reading that object. Put a collection on the class only when that sharing is intended.

## Summary

- Assigning `self.x` creates or updates an instance attribute; assigning `Class.x` changes a class attribute.
- Reading `item.x` searches the instance first and then the class.
- An instance attribute of the same name shadows a class attribute without deleting it.
- A mutable class attribute is shared when instances mutate that same object.
- Use a class attribute for a default or genuinely shared state, and an instance attribute for individual state.

The next lesson compares instance, class, and static methods. Knowing where the data lives helps you choose the right method type.
