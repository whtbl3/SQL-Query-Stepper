---
schema_version: 1
title: "Instance Methods, Class Methods, and Static Methods"
description: "Recognize methods receiving self, methods receiving cls, and functions placed in a class."
---

# Instance Methods, Class Methods, and Static Methods

## They live in a class, but what do they receive?

A familiar method such as `book.summary()` receives an instance through `self`. It reads or changes that instance's state. Python also lets a method receive the **class** instead, or receive neither automatically. The first parameter and decorator tell you which level a call works with.

| Definition | What Python passes automatically | Typical call |
| --- | --- | --- |
| Instance method | `self` — the instance | `item.method()` |
| `@classmethod` | `cls` — the class | `Item.method()` |
| `@staticmethod` | No automatic `self` or `cls` | `Item.method()` |

## A class method as an alternative constructor

A class has one `__init__`, but may accept initial data in several forms. `@classmethod` gives another construction path a clear name. It receives the calling class through `cls`, then uses `cls(...)` to create an instance.

`@classmethod` also suits an operation that reads class configuration without needing an instance. When called through a subclass, `cls` lets it read attributes overridden by that subclass. `@staticmethod` receives no `cls`, so hardcoding the base class name inside it does not automatically switch to a subclass. This distinction matters when a class family grows, even if the initial conversion example is small.

```python
class Temperature:
    def __init__(self, celsius):
        self.celsius = celsius

    def display(self):
        return f"{self.celsius:.1f} C"

    @classmethod
    def from_fahrenheit(cls, fahrenheit):
        return cls((fahrenheit - 32) * 5 / 9)

    @staticmethod
    def is_valid_celsius(value):
        return value >= -273.15

reading = Temperature.from_fahrenheit(68)
print(reading.display())
print(Temperature.is_valid_celsius(-300))
```

```text
20.0 C
False
```

`from_fahrenheit()` converts its input and calls `cls(...)`. Using `cls` instead of hard-coding `Temperature` also matters when a subclass inherits this constructor: calling it on the subclass creates a subclass instance.

## A static method receives neither object nor class

`is_valid_celsius()` computes from its `value` argument alone; it needs neither `self` nor `cls`. `@staticmethod` keeps the function inside the class without adding an argument to its calls. If a function is unrelated to the class, a module-level function may be clearer. A static method fits when its name clearly belongs with the class's operations.

Do not choose a decorator merely to call a method through the class name. Ask what the method needs to read: an instance's state, the class, or only its explicit arguments?

## Similar-looking calls, different implicit arguments

Both `item.method()` and `Item.method()` use a dot, but the decorator determines what Python supplies to the method. An instance method receives the calling object as `self`. A classmethod receives the class as `cls`, even when called through an instance. A staticmethod receives no implicit argument. Changing a decorator without changing the signature can therefore cause a missing or extra argument error. Read the definition together with the call rather than relying on call syntax alone.

In `from_fahrenheit`, `cls((fahrenheit - 32) * 5 / 9)` calls whichever class received the method. If `CelsiusReading` is a suitable subclass and calls `CelsiusReading.from_fahrenheit(68)`, `cls` is `CelsiusReading` and the result is an instance of the subclass. Hardcoding `Temperature(...)` would always create the base class, losing that ability. This is why an alternative constructor is often a classmethod. It transforms another input form into arguments understood by `__init__`, then lets the class create the object.

## How close should a staticmethod be to its class?

`is_valid_celsius(value)` reads no instance state and need not know the specific class. A staticmethod keeps the operation name near `Temperature`, helping callers find a related rule. But if the function is widely useful outside the class or says little about the class concept, a module-level function may be clearer. Placement inside a class gives it no special authority; it organizes the name. Do not turn every helper into a staticmethod merely because the file already contains a class.

A simple check asks where the necessary data comes from. `display()` needs `self.celsius`, so it is an instance method. `from_fahrenheit()` must create the type on which it was called, so it uses `cls`. `is_valid_celsius()` needs only `value`, so it requires no implicit object. With `Temperature.from_fahrenheit(32)`, conversion produces `0.0` Celsius; `display()` yields `"0.0 C"` because it formats one decimal place. `Temperature.is_valid_celsius(-300)` gives `False` because the value is below the limit; no instance is created for this check.
## Variation: a subclass gets the right type

`cls` is not fixed to the class in which the method was written. When a subclass calls an alternative constructor, Python supplies the subclass as `cls`:

```python
class Temperature:
    def __init__(self, celsius):
        self.celsius = celsius

    @classmethod
    def from_fahrenheit(cls, value):
        return cls((value - 32) * 5 / 9)

class RoomTemperature(Temperature):
    pass

reading = RoomTemperature.from_fahrenheit(32)
print(type(reading).__name__, reading.celsius)
```

```text
RoomTemperature 0.0
```

`RoomTemperature` has not redefined the method, but `cls` is `RoomTemperature` because that class received the call. Replacing `cls(...)` with `Temperature(...)` would produce the parent type. A classmethod used as an alternative constructor preserves the type when the class is extended.

## Variation: a staticmethod receives only explicit arguments

A staticmethod can also be called through an instance, but that instance is not passed to the function:

```python
class Temperature:
    @staticmethod
    def above_freezing(value):
        return value > 0

reading = Temperature()
print(Temperature.above_freezing(5))
print(reading.above_freezing(-2))
```

```text
True
False
```

The two calls provide only `5` and `-2`. Writing `reading.above_freezing(...)` does not cause the function to read `reading`'s state. If it needs `reading.celsius`, use an instance method.

## Three common mistakes

**Forgetting the classmethod decorator.** Defining a `cls` parameter without `@classmethod` does not make a class call pass the class automatically:

```python
class Temperature:
    def from_fahrenheit(cls, value):
        return value

print(Temperature.from_fahrenheit(68))
```

```text
TypeError: Temperature.from_fahrenheit() missing 1 required positional argument: 'value'
```

Add `@classmethod` if the method is meant to receive the class. Merely renaming `cls` to `self` is no fix: the parameter name does not create binding. The decorator and call site determine it.

**Keeping `self` in a staticmethod.** A staticmethod does not receive an instance automatically, so this signature demands two real arguments from the caller:

```python
class Temperature:
    @staticmethod
    def check(self, value):
        return value > 0

print(Temperature.check(5))
```

```text
TypeError: Temperature.check() missing 1 required positional argument: 'value'
```

If the operation needs only a number, define `def check(value)`. If it needs instance state, remove `@staticmethod` and call through an instance.

**Hard coding the parent class in an alternative constructor.** This code runs but creates the wrong type for a subclass:

```python
class Temperature:
    @classmethod
    def make(cls, value):
        return Temperature(value)

    def __init__(self, value):
        self.value = value

class RoomTemperature(Temperature):
    pass

print(type(RoomTemperature.make(5)).__name__)
```

```text
Temperature
```

If the subclass type should be preserved, return `cls(value)` instead. This is a contract error, not a syntax error, so check the type of the returned object.

## Edge cases and choosing a method

Passing `None` to `from_fahrenheit` raises `TypeError` on subtraction. If input can be absent, validate before calculating. A staticmethod that uses only outside arguments could live at module level if it does not belong to the class's concept. A classmethod commonly uses `cls` to read a class attribute or make an instance. Use an instance method if the operation changes one particular object's state. If a subclass's `__init__` needs extra arguments, an inherited classmethod using `cls(...)` must be adapted to supply them. `cls` preserves the type but does not automatically reconcile every constructor difference.

## Summary

- An instance method receives `self` and suits the state of one particular object.
- `@classmethod` receives `cls` and suits alternative constructors and class state.
- `@staticmethod` receives neither object nor class automatically; it uses caller supplied arguments.
- Choose the method type by the data it needs, not just by the dot at the call site.
- In an alternative constructor, `cls(...)` preserves a compatible subclass type.

The next lesson uses a property to control reading and assigning an attribute while retaining familiar dot syntax.
