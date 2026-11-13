---
schema_version: 1
title: "Special Methods for repr and =="
description: "Define how to represent and compare a value object."
---

# Special Methods for repr and ==

## Custom objects should work with familiar operations

A default object representation may reveal little useful information. Two separately created items with the same code may need to compare equal under a business rule.

**Special methods** let a class participate in language protocols. `__repr__` supplies a developer-oriented representation; `__eq__` participates in `==`.

```text
repr(item)       → Item.__repr__ → descriptive string
first == second  → equality processing → result
first is second  → identity check
```

Here equality depends on `code`. Two instances with code `"A"` compare equal but remain distinct objects. Value equality becomes a deliberate design choice.

The f-string conversion `{self.code!r}` uses the code's `repr`, retaining useful quotation marks and escapes so `Item('A')` is unambiguous.

## Follow one execution

```python
class Item:
    def __init__(self, code):
        self.code = code

    def __repr__(self):
        return f"Item({self.code!r})"

    def __eq__(self, other):
        if not isinstance(other, Item):
            return NotImplemented
        return self.code == other.code

first = Item("A")
second = Item("A")
print(repr(first))
print(first == second)
print(first is second)
```

```text
Item('A')
True
False
```

The three lines print a representation, equality by code, and identity. Two separate constructions give distinct objects, so is is false even though == succeeds under the class rule.

## Representation and identity do not define equality

Distinct objects may have matching readable descriptions, yet equality still needs an explicit rule. Comparing an item with plain text exposes an unsupported operand type.

```python
class Item:
    def __init__(self, code):
        self.code = code

    def __eq__(self, other):
        if not isinstance(other, Item):
            return NotImplemented
        return self.code == other.code

print(Item("A") == Item("A"))
print(Item("A") == "A")
```

```text
True
False
```

Two items with the same code compare equal, but an item is not equal to the raw code string under this interface. `NotImplemented` participates in the comparison protocol rather than making unsupported comparisons true.

## Why return NotImplemented?

When the other operand is unsupported, `__eq__` returns the special value `NotImplemented`, allowing Python's comparison protocol to continue. This differs from immediately returning `False` and from raising `NotImplementedError`.

Do not treat that sentinel as an application Boolean. For two supported `Item` instances, the method directly returns code equality.

## Equality affects other responsibilities

Hashing must agree with equality for dictionary keys. Defining `__eq__` without a suitable `__hash__` normally makes instances unhashable. Do not add a hash mechanically, especially when equality fields can change.

`__repr__` must return a string. It should aid diagnosis without leaking secrets into logs. A constructor-like representation is useful when feasible, not a promise that every representation can recreate its object.

Other protocols cover length, iteration, and context management. We introduce them where needed rather than adding every special method to every class.
