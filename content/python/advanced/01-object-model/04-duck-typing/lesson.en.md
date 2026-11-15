---
schema_version: 1
title: "Duck Typing and Replaceable Components"
description: "Write a function in terms of the behavior an object provides."
---

# Duck Typing and Replaceable Components

You have a function that sends a status line such as `"ready"` to a text destination. Today that destination is an in-memory buffer for a test; tomorrow it may be a text file or a logging object. If the function asks “is this exactly a `StringIO`?” before every write, each new component forces you to edit old code. What you need to know is whether the target can write strings under the same contract.

## What does a function really need to know?

When a function receives an object, it rarely uses every detail of that object's class. It may call only one method. If all the function needs is `write(text)`, requiring the argument to belong to one exact class narrows its use unnecessarily.

**Duck typing** focuses on behavior: an object that supplies the required operation with the same meaning can participate. The method name alone is not enough. Argument types, return values, errors, and side effects also form part of the behavioral contract.

The model of `send` is much smaller than the target's whole class:

```text
send(target, message)
  └─ builds one str ending in newline
      └─ calls target.write(str)
```

A **behavioral contract** is a promise about the operation a function uses: here, `write` accepts a `str` and actually records it. This is not a blind guess based on a method name. An object whose `write` accepts only `bytes`, or silently discards the data, does not make the same promise. The more precisely you state the contract, the more safely you can substitute components.

## Syntax of a behavior-based call

In `def send(target, message)`, `target` is a parameter for any object that meets the contract. `target.write(message + "\n")` looks up `write` on that object at runtime, appends a newline to the string, and passes one argument. `send` has no `isinstance` check and needs no common parent class. If `write` does not exist, Python raises `AttributeError`; if the argument is unsuitable, the implementation may raise `TypeError`. Those errors reveal where the contract was broken.

## The same call with different object types

```python
from io import StringIO

def send(target, message: str) -> None:
    target.write(message + "\n")

memory = StringIO()
send(memory, "ready")
print(memory.getvalue(), end="")
```

```text
ready
```

`send` calls `write` on the supplied object. It need not know that `StringIO` stores text in memory. We can make another object with compatible behavior:

Step by step, `memory = StringIO()` creates a text target. `send(memory, "ready")` builds `"ready\n"`, then `memory.write(...)` stores it. `memory.getvalue()` returns the stored text. `print(..., end="")` avoids adding a second newline. The table shows that the function relies on one operation, not on StringIO's storage details:

| Step | Relevant value | Effect |
| --- | --- | --- |
| `message + "\n"` | `"ready\n"` | Build one complete line |
| `target.write(...)` | Target receives a `str` | Store the line |
| `memory.getvalue()` | `"ready\n"` | Inspect what was stored |

```python
class Collector:
    def __init__(self):
        self.parts = []

    def write(self, text: str) -> int:
        self.parts.append(text)
        return len(text)

def send(target, message: str) -> None:
    target.write(message + "\n")

target = Collector()
send(target, "ready")
print("".join(target.parts), end="")
```

```text
ready
```

`Collector` does not inherit from `StringIO`. It satisfies the part of the interface that `send` uses. An object with `write(bytes)` instead of `write(str)`, however, would not substitute here even though the method name matches.

Send two messages to the same target. The function does not change; the target's state determines how the lines accumulate:

```python
from io import StringIO

def send(target, message):
    target.write(message + "\n")

memory = StringIO()
send(memory, "queued")
send(memory, "ready")
print(memory.getvalue(), end="")
```

```text
queued
ready
```

Another variation has a `write` method that returns `None` while still writing the text. `send` ignores the return value, so it works:

```python
class ConsoleWriter:
    def write(self, text):
        print(text, end="")

def send(target, message):
    target.write(message + "\n")

send(ConsoleWriter(), "ready")
```

```text
ready
```

If `send` later uses the count of characters returned by `write`, `ConsoleWriter` must change or cease to be compatible. A contract includes what the caller *actually uses*, not every ability that one implementation happens to provide.

## What does compatible behavior mean?

A shared method name is only the beginning of an interface. `send()` passes a `str` with a newline to `write`, so the target must accept a string in that form. The function ignores the return value, so this version does not care whether `write` returns a character count or `None`. If `send()` later checks the count, its contract becomes larger. Describe exactly what an operation needs from its argument; a small contract admits more implementations and is easier to test.

Imagine passing a file opened in binary mode. It has a `write` method, but it expects `bytes`. The current call passes `str` and fails. Duck typing does not mean types cease to matter. It means compatibility is judged through the operation used, rather than only through a class name or inheritance branch. Meaning matters too: a method that silently discards text might run without errors and still fail the application's purpose.

## Keep the contract small and clear

Do not write a chain of `isinstance` checks for every possible writer. Nor should you catch every error and silently ignore it: an incompatible object would then appear to have written successfully. Describe the ability the function actually needs and let a broken contract be visible. In the next section, `Protocol` gives us a way to state this interface for a type checker without requiring one inheritance tree.

## Let the object handle the operation

A chain of `isinstance` checks for `StringIO`, `Collector`, and every future target would make `send()` know about every implementation. Adding a new target would require editing a function that only needs to call `write`. Behavior-based design delegates the operation to the supplied object. This is ordinary polymorphism in Python: the call is the same, while each object performs it in its own way.

Validation can still make sense at a boundary that receives untrusted input. Within code with a clear contract, calling the operation directly is often easier to read than maintaining a type list. If the operation fails, the exception identifies a broken contract. Catching `AttributeError` or `TypeError` and silently proceeding can turn a programming error into missing data.

## Describe the shape with Protocol

An annotation such as `target: StringIO` names a concrete implementation and suggests `Collector` is invalid. A `Protocol` with `write(self, text: str) -> int` can describe the required structure for a static type checker. A Protocol is not automatic runtime validation for every call. At runtime Python still invokes the actual `write`, and an implementation can still fail.

Change `Collector.write` in your mind so that it only accepts `bytes`. Would you adapt `send()` or the collector? Your answer should follow the contract you want all targets to share.

If `send` promises to write text to a target accepting `str`, change `Collector` to accept `str`. Change `send` to bytes only if the API contract for all targets changes too; otherwise `StringIO` would cease to fit.

## Three common mistakes

**Mistake 1 — the object lacks the required operation.** The class name is unimportant, but `write` must exist:

```python
def send(target, message):
    target.write(message + "\n")

send(object(), "ready")
```

```text
AttributeError: 'object' object has no attribute 'write'
```

Supply a target that supports `write(str)`, such as the `StringIO()` or `Collector()` above. Do not hide the error and pretend delivery succeeded.

**Mistake 2 — same method name, different argument type.** This target deliberately accepts only `bytes`:

```python
class BinaryWriter:
    def write(self, data):
        if not isinstance(data, bytes):
            raise TypeError("bytes required")

def send(target, message):
    target.write(message + "\n")

send(BinaryWriter(), "ready")
```

```text
TypeError: bytes required
```

If `send` is a text API, fix or replace the target so it accepts `str`. Change `send` to use `.encode()` only when designing a binary-writer API; that change would break `StringIO`, which expects text.

**Mistake 3 — swallowing an error and reporting success.** This function prints `done` even though the message went nowhere:

```python
def send(target, message):
    try:
        target.write(message + "\n")
    except AttributeError:
        pass

send(object(), "ready")
print("done")
```

```text
done
```

Remove the silent `except`, or handle the failure at a program boundary where you can report an unsuitable target. A broken contract is not a message to discard.

## Boundaries and limits

An empty message still makes `send` write a newline; that is a contract choice, not a natural behavior of every writer. `None` cannot be added to `"\n"`, so callers must supply a string or the function must define a conversion policy. For a very large message, a target may write only part of it and report the character count; this `send` does not check for that. A writer whose `write` has different side effects, such as sending over a network, may be slow or fail in ways `StringIO` does not. Duck typing separates the interface; it does not guarantee equal reliability from all implementations.

## Keep in mind

- Duck typing judges an object by the behavior the caller needs.
- The contract includes arguments, used return values, errors, and the meaning of side effects.
- A small function can accept implementations without shared inheritance.
- Missing methods and wrong argument types should fail visibly, not be swallowed.
- Protocols in the next lesson let a static type checker describe this interface.

The next lesson uses ABCs and Protocols to state behavioral contracts at the type level. You will compare an interface based on explicit inheritance with one checked by structure.
