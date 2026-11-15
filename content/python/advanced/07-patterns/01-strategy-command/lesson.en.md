---
schema_version: 1
title: "Strategy and Command"
description: "Distinguish swapping an algorithm from packaging a request."
---

# Strategy and Command

## Two ways to move behavior into objects

A class does not need to keep every behavior in a chain of `if` statements. It can receive another object that decides part of the behavior. This arrangement is called **Strategy**: strategies share an interface, but each object implements a different algorithm.

**Command** answers a different question. It packages a request as an object that can be called later, queued, or recorded. A command usually holds the data needed for that execution.

## Strategy: swap the algorithm

```python
class Upper:
    def apply(self, text: str) -> str:
        return text.upper()

class Lower:
    def apply(self, text: str) -> str:
        return text.lower()

def transform(strategy, text: str) -> str:
    return strategy.apply(text)

print(transform(Upper(), "Hello"))
print(transform(Lower(), "Hello"))
```

```text
HELLO
hello
```

`transform` needs only the `apply` interface. Replacing the strategy object changes the algorithm; `transform` itself stays the same.

## Command: keep a request for execution

```python
class Upper:
    def apply(self, text: str) -> str:
        return text.upper()

class TransformCommand:
    def __init__(self, strategy, text: str):
        self.strategy = strategy
        self.text = text

    def execute(self) -> str:
        return self.strategy.apply(self.text)

command = TransformCommand(Upper(), "Hello")
print(command.execute())
```

```text
HELLO
```

The command holds both strategy and text. `execute()` may be called after the command is created. That is the key distinction: Strategy is a replaceable way of working; Command is a request that can be handed off or delayed. The two patterns may appear together, as they do here, but they do not have to.

## Look at when decisions are made

With Strategy, the caller chooses an algorithm and passes it to a coordinator. `transform(Upper(), "Hello")` and `transform(Lower(), "Hello")` have the same call structure; the strategy object changes the behavior. `transform` does not retain a request for later. It calls `apply` immediately. When behavior varies with configuration, user choice, or environment, supply a different strategy while keeping the coordination code.

Command turns a request into an object with identity and data. `TransformCommand` stores `strategy` and `text` at construction but acts only when `execute()` is called. That gap in time is the pattern's value: a command can be queued, logged, or sent to a worker. For retries, decide whether repeated execution is safe. Sending an email has side effects unlike a pure uppercase conversion.

## When is a function enough?

In Python, a function is also an object and can be passed around. If a strategy has only one operation, a function is often shorter than a class. A class becomes useful when behavior needs state, several methods, or a clearly checked interface. Do not add a class merely to match a pattern diagram; ask what need the object serves.

## Contracts and object state

Strategies need the same `apply(text) -> str` contract. A strategy that returns `None` or produces unexpected output cannot safely replace another. A `Protocol` can describe the shape for a type checker, but tests still need to check meaning. The example strategies have no state; classes make the pattern visible, while functions would be shorter for two simple transformations.

A command may keep a result, an executed flag, or an error, but that complicates its lifecycle. May `execute()` run twice? Is retry allowed after a failure? If a command enters a queue, who owns it? The pattern does not decide. In this example, two calls produce the same result because the operation has no side effect.

## Patterns can cooperate

The example Command contains a Strategy, but the concepts remain distinct. Strategy answers “which way should this work be done?” Command answers “which request will be performed, and when?” A command may call a function directly, and a strategy may be invoked without a command. Ask which design question you need to solve before introducing either object.

Check: constructing `TransformCommand(Lower(), "Hello")` does not yet compute the result. Calling `execute()` returns `"hello"`. The strategy is chosen at construction; the operation happens on execution.
## Three mistakes in replacing or delaying behavior

**Providing a strategy without the interface.** The consumer calls `apply`, so an object with only `format` does not meet the contract:

```python
class Formatter:
    def format(self, text):
        return text.upper()

def transform(strategy, text):
    return strategy.apply(text)

print(transform(Formatter(), "Hello"))
```

```text
AttributeError: 'Formatter' object has no attribute 'apply'
```

Implement `apply(text)` or use an adapter mapping `format` to `apply`. Replacing an object is safe only when it meets the same argument and result promises, not merely similar behavior.

**Executing a side-effecting command twice.** A command object does not automatically remember that it has run:

```python
class AddCommand:
    def __init__(self, target, value):
        self.target = target
        self.value = value

    def execute(self):
        self.target.append(self.value)

items = []
command = AddCommand(items, "A")
command.execute()
command.execute()
print(items)
```

```text
['A', 'A']
```

If a request should run once, the command must record execution and reject another call, or the calling system must avoid retrying. External side effects may also need an idempotency key or a result check. The Command pattern alone does not prevent repeated effects.

**Assuming a command copies its configuration object.** It holds a reference to the strategy, so mutation after construction can change the later result:

```python
class Prefix:
    def __init__(self, text):
        self.text = text

    def apply(self, value):
        return self.text + value

class Command:
    def __init__(self, strategy):
        self.strategy = strategy

    def execute(self):
        return self.strategy.apply("Book")

prefix = Prefix("Old: ")
command = Command(prefix)
prefix.text = "New: "
print(command.execute())
```

```text
New: Book
```

If the command must retain creation-time configuration, save the needed immutable values or create a separate configuration object. If it should use the newest configuration at execution, keeping the reference is intentional. State when the choice is made.

## Variation and design boundary

A strategy can be a function when the interface is one stateless transformation: `transform(strategy, text)` can call `strategy(text)` instead of `.apply(text)`. A command can likewise keep a function and arguments for later execution. Choose a class for state, metadata, retries, or methods such as `undo`. A command holding mutable data needs a snapshot-versus-reference decision. A mutable strategy needs a rule for reuse among commands. These questions matter more than pattern names.

## Edge cases

Empty text still becomes an empty string under `Upper.apply`; callers must decide whether that input is valid. A command that has not called `execute` has caused no side effect. One that has run can be called again unless code prevents it. If a queue holds a command for a long time, resources owned by its strategy must still be available at execution. Tests should cover the first call, repeated calls, and configuration changing before execution.

## Summary

- Strategy replaces an algorithm through a shared interface.
- Command packages a request and its data for execution at another time.
- Replacement strategies must honor argument, result, and error contracts.
- A side-effecting command needs a clear repeated-call or retry rule.
- Objects held by a command remain references unless explicitly snapshotted.

The final lesson contrasts Observer and State: notifying other parties differs from an object changing its own response according to state.
