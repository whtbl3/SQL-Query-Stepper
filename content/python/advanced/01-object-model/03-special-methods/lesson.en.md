---
schema_version: 1
title: "Special Methods for repr and =="
description: "Define how to represent and compare a value object."
---

# Special Methods for repr and ==

You create two `Item` objects for the same book code and print them to investigate a problem. Without a representation of your own, the default output tells you the type and identity but does little to help you find the book code. You also want `==` to compare the codes. Identity alone would say that two separately created instances differ even when their data means the same thing. The class must tell Python how to display and compare its objects.

## Where do familiar operations go with a new object?

`print(obj)`, `repr(obj)`, and `a == b` look like general Python operations. When an object belongs to a class you wrote, Python looks for corresponding **special methods** on that class. Defining one is not choosing an arbitrary name: it connects your class to language syntax and built-in functions.

`__repr__` gives a useful representation for debugging or inspecting an object in the REPL. `__str__` favors a display intended for readers; without it, Python falls back to `__repr__`. `__eq__` defines the meaning of `==`.

Think of familiar syntax as a request sent to an object:

```text
repr(item)       → Item.__repr__(item) → string for debugging
print(item)      → Item.__str__(item) or __repr__ → display string
first == second  → equality protocol → boolean or intermediate NotImplemented
```

A **representation** is a string that helps a programmer identify an object. **Equality** is the rule deciding whether two values should count as equal. These are type-level decisions. Python looks up special methods on the class; attaching a function with a familiar name to one instance does not redefine an operator for that instance.

## Which method serves which operation?

Inside a class, `def __repr__(self): ...` must return `str`. `def __str__(self): ...` must also return `str`, but it may use a friendlier display. `def __eq__(self, other): ...` receives the right operand of `==`; if it cannot compare with that type, it returns the singleton `NotImplemented` so Python can try another route. In an f-string, `!r` asks for the inner value's representation, putting a string code in appropriate quotes. Do not confuse `NotImplemented` with `NotImplementedError`: the first is an operator signal, the second is an exception.

## Equal objects can still be distinct

```python
class Item:
    def __init__(self, code: str):
        self.code = code

    def __repr__(self) -> str:
        return f"Item({self.code!r})"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Item):
            return NotImplemented
        return self.code == other.code

first = Item("BK104")
second = Item("BK104")
print(repr(first))
print(first == second)
print(first is second)
```

```text
Item('BK104')
True
False
```

`first == second` is `True` because `__eq__` compares `code`. `first is second` is `False` because they are separate instances. When `other` is not an `Item`, the method returns `NotImplemented` so Python has a chance to try the other comparison route; it is not Boolean `False`.

Follow the program in order. Two calls to `Item(...)` allocate two instances and give them the same `code`. `repr(first)` finds `Item.__repr__` and produces `Item('BK104')`; the quotes come from `!r`. `==` uses the `__eq__` rule, compares the codes, and yields `True`. `is` does not inspect the codes; it compares instance identity and yields `False`.

| Expression | Question Python answers | Result |
| --- | --- | --- |
| `repr(first)` | How should this look for debugging? | `Item('BK104')` |
| `first == second` | Are the codes equal? | `True` |
| `first is second` | Is this the same instance? | `False` |

## Where Python looks for a special method

The expression `first == second` asks Python to perform the object's comparison protocol. We often shorten this to `first.__eq__(second)`, although the full operation can also consider the right operand's type and `NotImplemented`. Crucially, Python looks up special methods on the class, rather than relying on a function named `__eq__` attached to one instance. A special method defines behavior for the type. The built-in `repr(first)` likewise uses the class's `__repr__`.

A useful `__repr__` makes an object recognizable during debugging. `Item('BK104')` shows the class and its code. The `!r` conversion in the f-string uses the string's representation, including appropriate quotes. `__str__` serves a different audience: a readable display for a person. You may implement both, but a pleasant display sentence is not necessarily a good debugging representation.

Add `__str__` while keeping `__repr__`. The two views now differ deliberately:

```python
class Item:
    def __init__(self, code):
        self.code = code

    def __repr__(self):
        return f"Item({self.code!r})"

    def __str__(self):
        return f"Book {self.code}"

item = Item("BK104")
print(item)
print(repr(item))
```

```text
Book BK104
Item('BK104')
```

Another variation uses `@dataclass(frozen=True)`, which you met in Intermediate. The decorator can generate consistent representation, equality, and hashing from immutable fields. Here we check two instances with the same code in a set:

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class Item:
    code: str

first = Item("BK104")
second = Item("BK104")
print(first == second)
print(len({first, second}))
```

```text
True
1
```

The set keeps one element because the objects have equal values and hashes based on `code`. The decorator does not know what a code means in your domain. If the same code could still refer to two different things in your application, choose different fields or a different comparison rule.

## Equality affects hashing

An object used as a dict key or set element needs a hash. If you implement `__eq__`, Python does not preserve the old identity-based hash. To keep the class hashable, define `__hash__` so that objects considered equal always have equal hashes. Fields used to compute a hash should not change while the object is in a dict or set.

`@dataclass` can generate several special methods from declared fields; you met it in the OOP section. Still, writing `__repr__` and `__eq__` by hand helps you read the behavior the decorator generates. In later lessons, `__iter__` and other methods will connect your objects to loops and collection operations.

## Equality should reflect the value's meaning

`is` asks whether two names refer to the same object. `==` asks whether the values compare equal according to their type. Comparing `code` makes sense for `Item` if that code identifies the item in the domain. If it is merely a changeable label, reconsider the rule. When implementing `__eq__`, ask whether two separate instances with the same code are interchangeable throughout the program. Select fields for equality because of their meaning, not just because they are easy to compare.

Returning `NotImplemented` for an unfamiliar type does not mean the entire expression returns that object. It signals Python to try the other operand's comparison or a fallback. Returning `False` immediately may prevent the other type from handling a comparison it understands.

## Equality and dictionary keys share a contract

A dictionary uses a key's hash to locate candidates and equality to decide matches. Equal objects must have equal hashes. If a hash depends on `code` and `code` changes after insertion, the dictionary does not move the key to its new hash location; a lookup may fail. Hashable value objects therefore usually keep equality fields immutable. When you define `__eq__` without a hash, Python sets `__hash__` to `None`, preventing accidental key use.

Predict `print(first)`, `str(first)`, and `repr(first)` for the class above. Which answer changes if you add `__str__`? This checks whether you can distinguish the two display paths.

All three display `Item('BK104')` because the class defines `__repr__` but not `__str__`. Adding `__str__` changes `print(first)` and `str(first)`; `repr(first)` still uses `__repr__`.

## Three mistakes when writing special methods

**Mistake 1 — `__repr__` returns something other than a string.** Python cannot use an integer as a representation:

```python
class Item:
    def __repr__(self):
        return 104

print(repr(Item()))
```

```text
TypeError: __repr__ returned non-string (type int)
```

Return a string that helps identify the object:

```python
class Item:
    def __repr__(self):
        return "Item('BK104')"
```

**Mistake 2 — assuming `other` has the same type.** Reading `other.code` from a string raises an exception:

```python
class Item:
    def __init__(self, code):
        self.code = code

    def __eq__(self, other):
        return self.code == other.code

print(Item("BK104") == "BK104")
```

```text
AttributeError: 'str' object has no attribute 'code'. Did you mean: 'encode'?
```

Check the type before reading the other object's field:

```python
    def __eq__(self, other):
        if not isinstance(other, Item):
            return NotImplemented
        return self.code == other.code
```

**Mistake 3 — implementing equality, then using an instance as a dict key.** Python disables the inherited hash when a class defines `__eq__`:

```python
class Item:
    def __eq__(self, other):
        return isinstance(other, Item)

prices = {Item(): 10}
```

```text
TypeError: unhashable type: 'Item'
```

If you need lookup by code, use an existing immutable key such as a string. Using `Item` itself as a key requires equality and hashing based on fields that will not change:

```python
code = "BK104"
prices = {code: 10}
print(prices[code])
```

## Boundaries and limits

`repr` and `str` must return strings even for an empty code; `Item('')` keeps the empty value visible instead of losing it in output. `__eq__` must handle other types without assuming an attribute exists. Unequal objects may share a hash; the important rule is that equal objects have the same hash. For mutable objects, do not hash a field that may change while the object is in a set or dictionary. Avoid placing secrets in `__repr__` simply because it helps debugging; logs and exceptions may show representations to a wider audience.

## Keep in mind

- `__repr__` and `__str__` return strings for different display purposes.
- `==` uses type-defined equality; `is` checks identity.
- `__eq__` should check the type of `other` before reading its fields.
- Equal objects need equal hashes if they will be used in a set or dict.
- Choose equality fields for their meaning in the domain, not convenience.

The next lesson turns to duck typing. Rather than ask which class an object belongs to, you will ask whether it provides the behavior your operation needs.
