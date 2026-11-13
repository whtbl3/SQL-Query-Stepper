---
schema_version: 1
title: "Your First Class and Object"
description: "Distinguish a class from objects created from it."
---

# Your First Class and Object

## Several records with the same role

Dictionaries can group order fields such as price, quantity, and status. With many orders, you may need shared rules for creating them and operations each order supports.

Functions and dictionaries remain useful. Object-oriented organization helps when related state and behavior describe a kind of object. A **class** provides that description; an **instance** is one concrete object created from it.

```text
Order class
    ├── first  → one order, total = 30
    └── second → another order, total = 25
```

The class is not a single order shared by everyone. Two calls to `Order()` create distinct objects. `first.total` and `second.total` are attributes belonging to the respective objects.

An initially empty class isolates this distinction. `pass` is a no-op that supplies a valid body; it does not ask Python to invent an implementation.

## Follow one execution

```python
class Order:
    pass
first = Order()
second = Order()
first.total = 30
second.total = 25
print(first.total)
print(second.total)
```

```text
30
25
```

Two calls to Order create first and second. Assigning first.total writes to first. Assigning second.total gives the other object a different value. The prints show that the attributes belong to their respective orders.

## Two names need not mean two orders

The number of names does not determine object count. One construction followed by assignment creates an alias, not another order.

```python
class Order:
    pass

first = Order()
first.total = 30
alias = first
alias.total = 50
print(first.total)
print(first is alias)
```

```text
50
True
```

`first` sees 50 because both names refer to the same order, confirmed by `is`. Independence requires a new object and an explicit initialization choice, not merely a different name.

## The dot identifies the owner

Read `first.total` as “the total of first.” Assigning it does not modify `second.total`. Separate objects retain separate state.

`alias = first`, however, creates a second name for the same order. Updating `alias.total` is visible through `first.total`. Assignment still does not copy objects.

Reading an attribute never assigned, such as `first.customer`, raises `AttributeError` here. Adding attributes manually after construction does not ensure every order has all required information. Initialization will address that next.

## When a class is unnecessary

Reading rows, calculating a total, and exporting it may need only a function and list. Classes are useful when a concept has its own state, related operations, and multiple instances; wrapping every value in a class adds no automatic benefit.

Numbers, strings, and lists already are objects in Python. `class Order` defines a new type for your problem. Next we centralize initial state and give the object its own operations.
