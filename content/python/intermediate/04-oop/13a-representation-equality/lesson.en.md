---
schema_version: 1
title: "Representation, Equality, and Hashing"
description: "Control repr, str, ==, and how an object can join a set or serve as a dict key."
---

# Representation, Equality, and Hashing

## Two questions about the same object

Printing a new instance initially gives Python's default representation with a type and object address. It identifies the object but does not show the data that distinguishes it. Special methods let us define a useful display.

`__repr__` provides a representation for debugging or inspecting an object in the REPL. `__str__` provides a reader-friendly string for `print()` or `str()`. If a class has no `__str__`, Python falls back to `__repr__`.

## Representation and equality

```python
class Coordinate:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __repr__(self):
        return f"Coordinate({self.x}, {self.y})"

    def __str__(self):
        return f"({self.x}, {self.y})"

    def __eq__(self, other):
        if not isinstance(other, Coordinate):
            return NotImplemented
        return (self.x, self.y) == (other.x, other.y)

    def __hash__(self):
        return hash((self.x, self.y))

first = Coordinate(2, 3)
second = Coordinate(2, 3)
print(repr(first))
print(str(first))
print(first == second)
print(len({first, second}))
```

```text
Coordinate(2, 3)
(2, 3)
True
1
```

`first` and `second` are distinct instances. `__eq__` makes `==` compare `(x, y)`, so it returns `True`. For another type, the method returns `NotImplemented`, giving Python a chance to try the other operand rather than deciding `False` too soon.

## Equality and hash must agree

Sets and dict keys use a **hash** to locate objects. If two objects compare equal, their hashes must also be equal. Here, `__eq__` and `__hash__` both use the same `(x, y)` pair, so the set retains one element for two equal coordinates.

Python deliberately makes a class unhashable when you define `__eq__` without defining `__hash__`. This prevents a set or dict from using a hash rule that conflicts with the new equality rule. Even with `__hash__`, do not change fields used in the hash while the object is in a set or serves as a dict key. In the next lesson, a frozen dataclass will help represent objects less likely to change in that way.

When reading a class with special methods, connect the external syntax to the called method: `repr(x)` to `__repr__`, `str(x)` to `__str__`, and `a == b` to `__eq__`.

## Identity, equality, and representation answer three questions

`first is second` is `False` because two constructor calls make two objects. `first == second` is `True` because `__eq__` compares `(x, y)`. `repr(first)` is a string showing the object's state to the programmer. These results do not conflict: an object has its own identity, but may have the same value as another and the same representation. Do not use `is` instead of `==` to compare data. `is` fits a singleton check such as `None` or the question of whether two names point to one object.

`__repr__` should show enough for a programmer to recognize the class and important fields. A constructor-like form such as `Coordinate(2, 3)` is useful when possible, but not every representation must be executable to reconstruct the object. `__str__` serves a friendlier display. If you define only `__repr__`, `print(first)` still has useful output through fallback; if you define both, `repr(first)` and `str(first)` can differ. When a list of instances is printed, Python typically uses each element's `repr`, so that method matters beyond direct calls.

## Hash requires stable state

Sets and dicts look up objects using a hash and then equality to distinguish them. The required rule is that if `a == b`, then `hash(a) == hash(b)`. The converse is not required: unequal objects may happen to share a hash. In the example, equality and hash both use `(x, y)`, so two coordinates with equal values count as one set element. But the class lets you change `x` after the object is in a set. Its new hash may no longer match the stored position, making lookups behave strangely. Fields participating in hash should stay stable while an object is in the collection.

Python disables the default hash when you define `__eq__` without a matching `__hash__`. That is a safeguard, not a random set error. If an object must be mutable, it is often better not to use it as a key; if it must be a key, consider an immutable value object such as the next lesson's frozen dataclass. Here, `len({first, second})` is 1 because equality finds the values equal and their hashes agree. If you remove `__hash__`, creating the set raises `TypeError` instead of printing 2; Python can no longer trust the class's hashing rule.
## Variation: define only repr

Without `__str__`, `str(object)` uses `__repr__` as a fallback. This is useful when you first need a clear view of state:

```python
class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __repr__(self):
        return f"Point({self.x}, {self.y})"

point = Point(1, 2)
print(repr(point))
print(str(point))
```

```text
Point(1, 2)
Point(1, 2)
```

A separate `__str__` is needed only if user facing display should differ from debugging representation. When you print a list of `Point` objects, each element's representation is used too, so `__repr__` is often a good starting point.

## Variation: equality differs from identity

Two class calls make distinct objects, even if you define equality by their shared data:

```python
class Point:
    def __init__(self, x):
        self.x = x

    def __eq__(self, other):
        if not isinstance(other, Point):
            return NotImplemented
        return self.x == other.x

first = Point(4)
second = Point(4)
print(first is second)
print(first == second)
```

```text
False
True
```

`is` does not call `__eq__`; it checks identity alone. `==` invokes the equality rule. `NotImplemented` tells Python this class does not know how to compare with the other type. It is not a boolean `False` to be used directly by callers.

## Three common mistakes

**Defining equality and using an object in a set without a hash.** Python disables the default hash when you add `__eq__`:

```python
class Point:
    def __eq__(self, other):
        return isinstance(other, Point)

print({Point()})
```

```text
TypeError: unhashable type: 'Point'
```

If an object should remain mutable, being unhashable can be appropriate. If it must be a key, design a value object with stable state and a `__hash__` rule consistent with `__eq__`.

**Returning a non-string from `__repr__`.** `repr` requires a string:

```python
class Point:
    def __repr__(self):
        return 7

print(repr(Point()))
```

```text
TypeError: __repr__ returned non-string (type int)
```

Return `"Point(...)"` or an f-string describing fields. Do not return a dict or tuple even if it contains the desired data.

**Returning a non-integer from `__hash__`.** Sets and dicts need an integer hash:

```python
class Point:
    def __hash__(self):
        return "point"

print(hash(Point()))
```

```text
TypeError: __hash__ method should return an integer
```

Use `return hash((self.x, self.y))` when equality uses the same pair of fields and those fields remain stable. A random number or string does not meet the contract.

## Edge cases and limits

For an object of another type, `__eq__` should return `NotImplemented` so Python can try the other side. If neither side knows how to compare, `==` usually yields `False`. Different objects may share a hash without being equal: the hash helps find a lookup area; equality decides whether the values match. Do not change `x` or `y` on a coordinate already used in a set or as a dict key if its hash depends on them. The set may no longer find it because storage used the old hash. The next lesson's frozen dataclass reduces the chance of direct field changes, but does not make nested mutable objects immutable.

## Summary

- `__repr__` supplies a representation; `__str__` supplies a display string.
- `is` compares identity; `==` uses `__eq__` to compare values.
- Equal hashable objects must have equal hashes.
- Adding `__eq__` without a suitable hash makes instances unhashable.
- Keep fields used in a hash stable while an object is in a set or is a dict key.

The next lesson uses dataclasses to generate common methods from fields and handle collection defaults correctly.
