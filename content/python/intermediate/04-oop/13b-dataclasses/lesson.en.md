---
schema_version: 1
title: "Dataclasses and Default Fields"
description: "Generate methods from fields and avoid sharing a mutable default."
---

# Dataclasses and Default Fields

## Less repetition, same meaning

In the previous lesson, we wrote `__init__`, `__repr__`, and `__eq__` ourselves. For a class mostly holding data, these methods often repeat the attribute list. `@dataclass` reads declared **fields** and generates these common methods.

```python
from dataclasses import dataclass

@dataclass(frozen=True, order=True)
class Card:
    rank: int
    suit: str

first = Card(2, "Hearts")
second = Card(2, "Hearts")
print(first)
print(first == second)
print(sorted([Card(10, "Spades"), first]))
```

```text
Card(rank=2, suit='Hearts')
True
[Card(rank=2, suit='Hearts'), Card(rank=10, suit='Spades')]
```

Here `@dataclass` generates `__init__`, `__repr__`, and `__eq__`. `order=True` also generates ordering comparisons based on fields from left to right. `frozen=True` prevents reassigning fields after creation; it also lets the dataclass generate a matching hash when the fields are hashable. These choices should reflect the type's meaning, not become automatic switches.

## A mutable default needs a new object per instance

Suppose each instance has a list. Writing a list directly as a default makes “who owns this list?” a dangerous question. With a dataclass, use `field(default_factory=list)` to create a fresh list for every instance:

```python
from dataclasses import dataclass, field

@dataclass
class ReadingList:
    name: str
    titles: list[str] = field(default_factory=list)

first = ReadingList("First")
second = ReadingList("Second")
first.titles.append("Atlas")
print(first.titles)
print(second.titles)
```

```text
['Atlas']
[]
```

The lists are separate. `default_factory` is not a shared list; it is a function called for each new instance.

## A dataclass remains a class

You can still add your own methods, use properties, or compose a dataclass with other objects. `@dataclass` only generates repetitive code from fields; it does not decide what behavior the class should have. When reading a dataclass, inspect field order, defaults, and decorator options before predicting repr, equality, or ordering.

## Field declarations determine several behaviors

`@dataclass` reads annotated fields in declaration order. It uses that order for `__init__` arguments, `repr`, and comparison when `order=True` is enabled. Thus `Card(2, "Hearts")` binds `2` to `rank` and `"Hearts"` to `suit`; sorting compares `rank` before `suit`. That is a mechanical rule, not necessarily the order you want in a game. If suit should compare before rank, you must redesign the fields or write a comparison rule. The decorator generates methods, but does not understand the business meaning of a field.

Type annotation `rank: int` helps readers and checking tools, but an ordinary dataclass does not enforce an integer at runtime. `Card("high", "Hearts")` may be constructed; trouble may appear only when sorting it beside a card whose rank is an integer. If the class needs an invariant, `__post_init__` can validate after the generated `__init__` runs. With `frozen=True`, reassignment of a field is blocked, but if a field contains a mutable object such as a list, that inner object can still change. “Frozen” does not make every nested object immutable.

## A default factory creates values at the right time

In `ReadingList`, `field(default_factory=list)` retains function `list` and calls it for each new instance that needs the default. It does not call `list()` once at class definition. Thus `first.titles` and `second.titles` are separate lists, and appending to one does not affect the other. If a caller supplies their own `titles`, the dataclass uses that list; the default factory runs only when the argument is omitted. This resembles the mutable default function lesson, but applies to instance fields.

A dataclass fits a type that mainly carries values and whose generated equality, representation, and ordering reflect its meaning. A class with substantial changing state or specialized behavior can still be a dataclass, but the decorator does not replace that design work. In the `Card` example, cards with equal rank and suit compare equal because generated `__eq__` uses the fields; `sorted` puts rank 2 before rank 10 because `order=True` compares rank first. Without `order=True`, sorting two cards raises `TypeError` because the class has no generated order comparisons. Read decorator options before predicting behavior.
## Variation: the caller supplies a list

`default_factory` runs only when an argument is omitted. If a caller supplies a list, the dataclass uses that same list:

```python
from dataclasses import dataclass, field

@dataclass
class ReadingList:
    name: str
    titles: list[str] = field(default_factory=list)

source = ["Atlas"]
reading = ReadingList("Weekend", source)
source.append("Orbit")
print(reading.titles)
```

```text
['Atlas', 'Orbit']
```

`reading.titles` and `source` refer to one list because the caller passed it in. `default_factory` does not copy an argument. If the class must own a separate list even when one is supplied, copy it explicitly in `__post_init__` or a custom constructor.

## Variation: a default factory with initial content

A factory can create a new collection containing an initial element. Each instance still gets its own list:

```python
from dataclasses import dataclass, field

@dataclass
class ReadingList:
    titles: list[str] = field(default_factory=lambda: ["Untitled"])

first = ReadingList()
second = ReadingList()
first.titles.append("Atlas")
print(first.titles)
print(second.titles)
```

```text
['Untitled', 'Atlas']
['Untitled']
```

The `lambda` runs for each instance that needs a default. It is not a list made once when the class is declared. For complicated default logic, a named function is clearer than a complex `lambda`.

## Three common mistakes

**Using a list directly as a field default.** Dataclasses reject this common mutable default when the class is defined:

```python
from dataclasses import dataclass

@dataclass
class ReadingList:
    titles: list[str] = []
```

```text
ValueError: mutable default <class 'list'> for field titles is not allowed: use default_factory
```

Use `titles: list[str] = field(default_factory=list)` and import `field`. This creates a new collection for each constructor call instead of putting one list into several instances.

**Assuming `frozen=True` freezes nested objects.** Frozen prevents reassignment of a field, but a nested list can still be changed:

```python
from dataclasses import dataclass, field

@dataclass(frozen=True)
class ReadingList:
    titles: list[str] = field(default_factory=list)

reading = ReadingList()
reading.titles.append("Atlas")
print(reading.titles)
```

```text
['Atlas']
```

For a more deeply immutable value object, use a tuple field (`tuple[str, ...]`) and avoid nested mutable objects. `frozen=True` does not turn a list into a tuple.

**Relying on a type annotation for runtime validation.** `rank: int` does not reject a string by itself:

```python
from dataclasses import dataclass

@dataclass
class Card:
    rank: int

card = Card("high")
print(card.rank)
```

```text
high
```

If `rank` must be an integer, add `__post_init__` to validate and raise a clear error. Annotations help readers and static analysis tools; an ordinary dataclass does not enforce types at construction.

## Edge cases and limits

`field(default_factory=list)` applies when an argument is omitted, but `ReadingList("Weekend", None)` keeps `None`; it does not make a list automatically. If `None` means “use the default,” handle it explicitly in `__post_init__`. `order=True` compares fields in declaration order, not an order inferred from your domain. In `Card`, rank is compared before suit. If rank is sometimes a string, sorting mixed integers and strings can raise `TypeError`. A frozen dataclass is hashable only when its hash participating fields are hashable too; a list still makes `hash(reading)` fail. Choose decorator options to match the value object's real contract.

## Summary

- `@dataclass` generates common methods from declared fields and selected options.
- Field declaration order affects the constructor, repr, and ordering.
- Use `field(default_factory=list)` for a separate default collection per instance.
- The factory does not copy a collection that the caller explicitly supplies.
- `frozen=True` prevents field reassignment, not mutation of every nested object.

The next lesson turns from object design to program verification: write tests for behavior instead of only inspecting output by eye.
