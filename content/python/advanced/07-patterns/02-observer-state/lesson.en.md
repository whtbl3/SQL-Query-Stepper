---
schema_version: 1
title: "Observer and State"
description: "Distinguish change notifications from state-dependent behavior."
---

# Observer and State

## One event, several interested parties

When one object changes, other objects may need to know. If the source calls every recipient by name, it must know too many other classes. **Observer** introduces a list of listeners: interested parties register first, and the source notifies them when an event occurs.

```python
class EventSource:
    def __init__(self):
        self.listeners = []

    def subscribe(self, listener):
        self.listeners.append(listener)

    def emit(self, text: str):
        for listener in self.listeners:
            listener(text)

source = EventSource()
source.subscribe(lambda text: print(f"seen: {text}"))
source.emit("ready")
```

```text
seen: ready
```

`EventSource` knows that each listener can be called with text. It need not know whether a listener prints, stores, or otherwise handles that text. In a larger system, you must also consider unsubscription and what happens if a listener raises an error.

## Observer needs a notification policy

In the example, `subscribe` appends a listener and `emit` calls listeners in registration order. This is synchronous: `emit` finishes only after all listeners have been called. If one raises, the loop stops and later listeners receive nothing. That is this code's behavior, not a required law of Observer. A system might catch errors per listener, collect them, or deliver events asynchronously. Its contract should say which, so notifications are not silently lost.

Listeners may be functions, closures, or callable objects. The source only needs to call each with text. Changes to the listener list also need rules. Registering the same listener twice yields two notifications. Unsubscribing during `emit` can affect the iteration unexpectedly. A fuller implementation often has `unsubscribe` and chooses whether to iterate over a snapshot or the live list.

## State: same call, different behavior

**State** concerns an object's *own behavior* as its state changes. A player in `Idle` responds to `play()` differently from one in `Playing`. We can place each state's behavior in a separate object.

```python
class Idle:
    def play(self, player):
        player.state = Playing()
        return "started"

class Playing:
    def play(self, player):
        return "already playing"

class Player:
    def __init__(self):
        self.state = Idle()

    def play(self):
        return self.state.play(self)

player = Player()
print(player.play())
print(player.play())
```

```text
started
already playing
```

After the first call, `player.state` becomes `Playing`. The second call is still `player.play()`, but a method on a different state object runs. Observer notifies others; State changes how an object responds to a call. With only two states and a few short branches, an `if` may be clearer. The pattern helps when states and transition rules make one method hard to read.

## State needs explicit transitions

`Player` starts in `Idle`. `player.play()` delegates to `Idle.play`, which replaces `player.state` with `Playing` and returns `"started"`. The next call delegates to `Playing.play` and returns `"already playing"` without changing state. The variation comes from the current state object, not an `if` chain in `Player.play`.

With `pause`, `stop`, and more states, make a table of every event in every state: what output does it produce, and what state follows? The table reveals undefined transitions. Should `pause` in `Idle` raise, do nothing, or change state? The pattern gives behavior a location; it does not decide the domain rule. Tests should cover sequences of transitions, because a call's result depends on earlier calls.

## Two different design questions

Observer asks “who needs to know about this event?” State asks “how does this object respond in its current state?” A player could use both: a state object decides `play()` and the player then emits `"started"` to listeners. The responsibilities remain distinct. For a small system, a callback list or a few `if` branches may be clearer than several pattern classes.

Check: after two `player.play()` calls, the state remains `Playing` and a third call still returns `"already playing"`. `Playing.play` contains no transition back to `Idle`.
## Three errors needing explicit policies

**Subscribing the same listener twice.** A list keeps both occurrences; one event calls the callback twice:

```python
class EventSource:
    def __init__(self):
        self.listeners = []

    def subscribe(self, listener):
        self.listeners.append(listener)

    def emit(self, text):
        for listener in self.listeners:
            listener(text)

source = EventSource()
def show(text):
    print(text)
source.subscribe(show)
source.subscribe(show)
source.emit("ready")
```

```text
ready
ready
```

If each listener should register once, `subscribe` must check before appending or use a uniqueness-preserving structure. If duplicate subscriptions are intentional, a list is fine. State the contract.

**One listener failure prevents later delivery.** A synchronous implementation stops as soon as an exception escapes:

```python
def bad(text):
    raise ValueError("failed")

def good(text):
    print("received", text)

listeners = [bad, good]
try:
    for listener in listeners:
        listener("ready")
except ValueError as error:
    print(error)
```

```text
failed
```

There is no `received ready`: the first listener interrupts the loop. If every listener must be tried, catch each error inside the loop, record it, and continue. If any failure should stop the event, the current behavior may be right. Do not silently lose information with `except: pass`.

**No transition for an event in the current state.** Delegating to a state object without the method fails:

```python
class Idle:
    def play(self, player):
        player.state = Playing()

class Playing:
    pass

class Player:
    def __init__(self):
        self.state = Idle()

    def play(self):
        self.state.play(self)

player = Player()
player.play()
player.play()
```

```text
AttributeError: 'Playing' object has no attribute 'play'
```

Implement `Playing.play` with an explicit “already playing” result, no-op, or named exception. A state × event table exposes undefined cells before users reach them.

## Variation: separate notification from transition

A `Player` can move from Idle to Playing and then emit `"started"` to listeners. The state object decides the transition; Observer delivers notification after it succeeds. If you emit first and transition fails, listeners have heard an event not reflected in real state. That order is part of the contract. For an event with an external side effect, an error between the two steps needs a recording or retry rule. The patterns do not provide atomicity automatically.

## Edge cases and limits

A source with no listeners can emit without invoking a callback. A listener added while iterating a list can affect the current emission; a stable implementation may iterate `tuple(self.listeners)` as a snapshot. The initial state must be set during object construction. With few states and events, a short `if` can be clearer than several classes. As transitions grow, write the state table first and test call sequences rather than only isolated methods.

## Summary

- Observer holds listeners and delivers events to interested parties.
- State changes an object's own behavior according to its current state.
- Duplicate subscriptions and listener failures need clear delivery policies.
- Every state × event pair needs a transition or specified rejection.
- The patterns can work together, but transition and notification order must be chosen.

You have completed the course from basic data and functions to object models, resources, iteration, and concurrency. In your own projects, start with contracts and edge cases, then choose the smallest structure that preserves the behavior.
