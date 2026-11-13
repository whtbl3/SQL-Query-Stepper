---
schema_version: 1
title: "Duck Typing and Replaceable Components"
description: "Write a function in terms of the behavior an object provides."
---

# Duck Typing and Replaceable Components

## Does a function need a class or a capability?

A message function may write to a real file in use and to memory during tests. Requiring one concrete disk-file class would make a simple output check depend unnecessarily on filesystem setup.

Instead, require a compatible `write(text)` operation. Focusing on the needed behavior rather than a shared inheritance tree is commonly called **duck typing**.

```text
send(target, message)
        ↓ requires write(text)
        ├── text file → filesystem output
        └── StringIO → in-memory output
```

`StringIO` supplies `write`; `getvalue()` retrieves the stored text for checking. `send` itself does not require `getvalue`, which belongs to the caller's specific choice of destination.

This extends the interface idea from composition: a report relies on compatible `render` behavior, not the formatter's internals.

## Follow one execution

```python
from io import StringIO
def send(target, message):
    target.write(message + "\n")

memory = StringIO()
send(memory, "ready")
print(memory.getvalue(), end="")
```

```text
ready
```

StringIO receives the line through write. After the call, getvalue reads the stored text. send never calls getvalue, so another destination only needs the write contract.

## A custom object can be a destination

A writer need not inherit from a file class. This collector implements the text-writing behavior actually required by `send`.

```python
class Collector:
    def __init__(self):
        self.parts = []

    def write(self, text):
        self.parts.append(text)
        return len(text)

def send(target, message):
    target.write(message + "\n")

target = Collector()
send(target, "ready")
print("".join(target.parts), end="")
```

```text
ready
```

`send` never accesses `parts`; inspection belongs to the caller. The writer returns an accepted character count even though `send` currently ignores it. Explicit contracts make replacement easier to verify.

## A matching method name is insufficient

A binary stream also has `write`, but it expects `bytes`, not `str`. Compatibility includes argument types, result meaning, failure behavior, and side effects.

The destination must also remain open during the call. `send` does not close it because it does not own its lifecycle. The caller that opened a file manages it with `with`.

## Keep failures understandable

Avoid checking every possible concrete writer class. A small interface accommodates new destinations without editing the function. Do not swallow every error either, since an incompatible object would appear to succeed.

Type hints can document interfaces. `typing.Protocol` describes required behavior without requiring direct inheritance, but annotations do not automatically enforce every condition at runtime.

Define the smallest capability the function needs. Next, the iteration protocol shows how many sources supply items to the same `for` loop.
