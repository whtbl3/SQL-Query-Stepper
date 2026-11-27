---
schema_version: 1
title: "Attributes, self, and Methods"
description: "Initialize attributes and calculate a result for the current instance."
---

# Attributes, self, and Methods

An empty class lets us create instances, but the caller must add every attribute manually. If an essential attribute is forgotten, the error appears later. `__init__` collects initial state setup in one place. An **instance method** uses `self` to read or change the state of the instance receiving the call.

## Trace one call

A method can call another method on the same instance through `self`. For example, `self.summary()` inside another method uses that object's title and author. This avoids copying the same string construction rule into several places. But methods calling each other in a cycle without a stopping condition create unintended recursion; trace the call path as you would for ordinary functions.

```python
class Book:
    def __init__(self, title, author):
        self.title = title
        self.author = author

    def summary(self):
        return f"{self.title} by {self.author}"

first = Book("The Last Map", "Nora Bell")
second = Book("Winter Letters", "Evan Reed")
print(first.summary())
print(second.summary())
```

```text
The Last Map by Nora Bell
Winter Letters by Evan Reed
```

`Book("The Last Map", "Nora Bell")` creates an instance and Python calls `__init__` to set it up. `title` and `author` are parameters of the call; `self.title` and `self.author` are attributes saved on the instance. `__init__` prepares the object and does not need to return it.

When `first.summary()` runs, Python supplies `first` as `self`. A call through `second` supplies `second`. The same method code therefore reads each object's own data. You do not pass `self` manually in an ordinary method call.

## An attribute is not a local name

If `__init__` merely wrote `title = title`, the value would not be attached to the instance; `first.title` would still be missing after the method ended. `self.` is the part that makes data live with the object. A temporary value used only during one calculation can instead remain local to a method.

`summary()` **returns** a string rather than printing it. A caller can print, save, or test the result. When reading a class, trace which attributes each method uses and whether it changes instance state or only returns a new value.

## Trace state through a method call

`__init__` runs when an instance is created and receives the new object as `self`. Parameter `title` exists only during the active call; `self.title` lives on the instance after the call ends. Python does not automatically turn a parameter name into an attribute of the same name. `self.title = title` does that work: the right side reads the parameter and the left side assigns the attribute. Without that line, `summary()` raises `AttributeError` when it reads `self.title`. When reading a constructor, examine each `self...` assignment and ask which invariant it establishes.

You can think of `first.summary()` as `Book.summary(first)` in terms of passing the instance to the method. The dotted form reads better, but this comparison explains why a method defines `self` first while a caller passes no extra argument. `self` is a convention, not a special Python keyword; keeping it helps readers recognize its role immediately. `second.summary()` uses the same function code with a different object, so the result differs. Behavior is shared; state belongs to each instance.

## What should a method return?

`summary()` returns a string so its caller can decide how to use it. If the method only calls `print()`, the caller cannot easily combine its summary into another report; the implicit return value is `None`. This difference matters for tests: `assertEqual(book.summary(), "...")` checks a returned value, while printed output needs separate capture. A method may change state and return a result, but make both effects clear in its name and description so the caller knows whether the object changes.

If an empty title is forbidden, `__init__` can check and raise `ValueError` before saving state. A rule enforced during construction lets other methods trust that a valid `Book` has a title. But if `book.title = ""` remains unrestricted afterward, the invariant can still be broken; a later property lesson offers a way to control assignment. In the current example, predict `first.summary()` after changing `second.title`: the first result stays the same because `self` is `first` in that call and the instances have separate state.
## Variation: a method changes state

Not every method only reads. `rename()` changes the title of the instance receiving the call. Comparing two objects afterward shows that `self` does not point to one shared place:

```python
class Book:
    def __init__(self, title):
        self.title = title

    def rename(self, title):
        self.title = title

first = Book("The Last Map")
second = Book("Winter Letters")
first.rename("The New Map")
print(first.title)
print(second.title)
```

```text
The New Map
Winter Letters
```

`first.rename(...)` supplies `first` as `self`, so the assignment changes only `first.title`. `second` keeps its previous title. If you need to keep the old title too, the method must return it before replacing it or save a history in another attribute. Python does not copy the object automatically before a change.

## Variation: view the method call from the class

Dot syntax hides one argument. For an ordinary method, `first.summary()` and `Book.summary(first)` both use `first` as `self`:

```python
class Book:
    def __init__(self, title):
        self.title = title

    def summary(self):
        return self.title

first = Book("The Last Map")
print(first.summary())
print(Book.summary(first))
```

```text
The Last Map
The Last Map
```

Use `first.summary()` for an ordinary method call. The second form merely reveals that Python passes the instance to the first parameter. `self` is a convention, not a keyword that acts on its own without an object being passed.

## Three mistakes to recognize

**Forgetting `self.` when storing an attribute.** Assignment `title = title` works only with a local name, leaving the instance without a title:

```python
class Book:
    def __init__(self, title):
        title = title

book = Book("The Last Map")
print(book.title)
```

```text
AttributeError: 'Book' object has no attribute 'title'
```

Change the assignment to `self.title = title`. Read it from right to left: take the argument `title` and store it in the current instance's `title` attribute.

**Returning a value from `__init__`.** Python creates the instance before it calls the initializer; the initializer only prepares state:

```python
class Book:
    def __init__(self, title):
        self.title = title
        return title

Book("The Last Map")
```

```text
TypeError: __init__() should return None, not 'str'
```

Remove `return title`. If you need the title later, read `book.title` or call a method that returns it. A bare `return` is permitted but usually unnecessary.

**Passing `self` a second time.** When calling through an instance, Python has already passed that instance to the method:

```python
class Book:
    def summary(self):
        return "ready"

book = Book()
print(book.summary(book))
```

```text
TypeError: Book.summary() takes 1 positional argument but 2 were given
```

Call `book.summary()` instead. Only when deliberately calling through the class do you write `Book.summary(book)` as in the earlier variation; the two forms supply arguments differently.

## Edge cases and valid state

`Book("")` still makes an object in the first example because `__init__` does not check for an empty title. If a title must contain text, check `if not title: raise ValueError(...)` before storing it. With `None`, `f"{self.title}"` might turn bad input into the string `"None"`; a constructor should define accepted types and values. A method that only reads state can return a value. A method that changes state should make clear what it changes and whether its caller needs a result. Assigning an attribute externally after construction can still break an invariant; the later property lesson addresses that boundary.

## Summary

- `__init__` establishes state on a new instance; it does not return that instance.
- `self.title = title` stores a parameter on the object; `title = title` does not.
- Calling `book.method()` automatically passes `book` into `self`.
- An instance method can read or change the state of the particular instance receiving the call.
- Check invariants in the constructor when empty or invalid state is disallowed.

The next lesson examines class attributes: which data belongs to an instance, which data is shared on the class, and why attributes with the same name can produce different results.
