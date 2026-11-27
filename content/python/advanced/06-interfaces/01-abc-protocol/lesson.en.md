---
schema_version: 1
title: "ABCs and Protocols"
description: "Distinguish inheritance-based contracts from structural ones."
---

# ABCs and Protocols

## Is a shared method name already a contract?

Two classes may both define `format(text)`. To be interchangeable, they must also agree on arguments, return values, and error behavior. That set of requirements is an **interface**. Python offers several ways to express an interface; two worth learning are `ABC` and `Protocol`.

## ABC: subclasses must complete the method

An `ABC` is a parent class that can declare an **abstract method**. A subclass must implement it before an instance can be created. Python checks this when the object is instantiated.

```python
from abc import ABC, abstractmethod

class Formatter(ABC):
    @abstractmethod
    def format(self, text: str) -> str:
        ...

class UpperFormatter(Formatter):
    def format(self, text: str) -> str:
        return text.upper()

print(UpperFormatter().format("hello"))
```

```text
HELLO
```

`Formatter` states that subclasses need `format`. It does not provide a complete formatter itself, so `Formatter()` cannot be instantiated. An ABC is useful when classes truly belong to one family and can share code from a parent class.

## Protocol: the structure is enough

With a `Protocol`, a class does not need to name the protocol as a parent. It only needs to provide the methods the protocol describes. This is **structural typing**.

```python
from typing import Protocol

class Formattable(Protocol):
    def format(self, text: str) -> str:
        ...

class LowerFormatter:
    def format(self, text: str) -> str:
        return text.lower()

def render(formatter: Formattable, text: str) -> str:
    return formatter.format(text)

print(render(LowerFormatter(), "HELLO"))
```

```text
hello
```

`LowerFormatter` does not inherit from `Formattable`. A type checker can still recognize its matching method. A type hint does not validate every call at runtime; passing an object without `format` still fails when the method is called.

## Define the interface at its point of use

Start with `render`: it needs an object whose `format(text)` returns a string. It does not need to know how that object is constructed, what state it stores, or which class it inherits. A useful interface therefore describes the caller's actual needs. Adding `save`, `reset`, and `describe` just because one formatter has them burdens other implementations with methods `render` never uses.

Annotations help readers and type checkers understand intent, but they cannot prove behavior. A class may have the right signature and still return an incorrect string or raise an unexpected exception. Test implementations with a shared set of cases: empty input, mixed case, and invalid input if the contract specifies it. ABC and Protocol describe shape; the meaning of results still needs explanation and tests.

## Which one fits?

Use an ABC when you want an explicit parent–child relationship, shared implementation, or an error as soon as someone instantiates an incomplete class. Use a Protocol when you need a capability without forcing classes into one inheritance tree. In either case, the method name alone is not enough: the promised behavior is the contract that matters.

## Two different times for checks

An ABC prevents instantiation of a subclass that still has abstract methods. That catches one kind of omission at runtime, but the method's body may still be wrong. A Protocol lets a type checker compare structure during analysis; a class participates without declaring inheritance. If no type checker runs, the annotation remains documentation. At runtime an object lacking the method can be passed to `render` until `formatter.format(text)` executes and raises.

A Protocol normally does not need `@runtime_checkable`. That decorator permits certain `isinstance` checks, but those checks do not validate full signatures or method meaning. Untrusted input may need separate validation.

## A family relationship or a capability?

An ABC fits implementations that genuinely form a family, share code, or need a common lifecycle. A Protocol fits otherwise independent classes that offer one small capability. A file-like object, a custom buffer, and a third-party adapter may all provide `write` without needing one shared base class. Choose according to the design relationship.

Check: `LowerFormatter` can be passed to `render` without inheriting `Formattable` because its `format(str)` method matches the required structure. Removing the method gives a static type error, and the runtime call inside `render` raises `AttributeError`.
## Three mistakes about where a contract is checked

**Instantiating an unfinished ABC.** `@abstractmethod` blocks construction until a subclass implements the method:

```python
from abc import ABC, abstractmethod

class Formatter(ABC):
    @abstractmethod
    def format(self, text):
        ...

Formatter()
```

```text
TypeError: Can't instantiate abstract class Formatter without an implementation for abstract method 'format'
```

Implement `format` in a subclass and instantiate that subclass. An ABC detects a missing method at construction; it does not prove an implementation returns the correct string.

**Assuming a Protocol blocks wrong objects at runtime.** Its annotation helps a type checker, but Python reaches the method access at runtime:

```python
from typing import Protocol

class Formattable(Protocol):
    def format(self, text: str) -> str:
        ...

def render(formatter: Formattable):
    return formatter.format("hello")

print(render(object()))
```

```text
AttributeError: 'object' object has no attribute 'format'
```

Pass an object with a suitable method. If data comes from an untrusted source, runtime validation may also be necessary; type hints do not enforce the contract for you.

**Using `isinstance` with a Protocol that has no runtime checking.** An ordinary Protocol serves static typing:

```python
from typing import Protocol

class Formattable(Protocol):
    def format(self, text: str) -> str:
        ...

print(isinstance(object(), Formattable))
```

```text
TypeError: Instance and class checks can only be used with @runtime_checkable protocols
```

Add `@runtime_checkable` if this test is truly needed. But a runtime check only examines the presence of required members; it does not fully verify signature or behavior. Do not treat it as a complete contract test.

## Variation: implementations without a common parent

An `UpperFormatter` inheriting an ABC and a `LowerFormatter` merely matching a Protocol can both be used through a caller's `format` call. The distinction is **when a missing method is found**. An ABC blocks incomplete subclasses at construction. A Protocol can be analyzed by a type checker if you run one, while runtime may still accept a wrong object until method access. A shared method name does not guarantee both implementations handle empty input or return strings; common behavior tests check that promise.

## Edge cases and limits

An implementation with `format` that returns `None` may pass a presence check, then break a caller concatenating strings. An overly broad Protocol forces classes to provide methods consumers never use. ABCs help when code is shared or incomplete subclasses should be blocked. Protocols fit independent classes that share one ability. `@runtime_checkable` does not turn a Protocol into full data or behavior validation. Specify exception and return contracts for invalid input, then test them.

## Summary

- An interface includes signature, return value, and behavior on which a consumer relies.
- An ABC blocks construction while abstract methods remain unimplemented.
- A Protocol describes structural ability without forcing inheritance.
- Type hints and runtime checks do not prove method behavior is correct.
- Keep an interface small around the methods a consumer actually needs.

The next lesson applies interfaces to the dependency path between core processing and replaceable implementations.
