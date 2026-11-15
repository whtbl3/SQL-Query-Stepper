---
schema_version: 1
title: "Your first class and instance"
description: "Distinguish a class from instances created from it."
---

# Your first class and instance

In earlier lessons, you stored a book in a dict such as `{"title": "The Last Map"}`. With many books, one dict might accidentally use the key `title` while another uses `name`. Code that reads them must keep checking. We want to say clearly “this is a Book” and create several books in a consistent way. A **class** gives Python a type you define; an **instance** is a particular object created from that class.

This lesson focuses on the boundary between a class, an instance, and a name referring to an instance. We do not need methods or inheritance yet. Once you understand the boundary, you can see why two objects of the same type can have different state, and why `second = first` does not create a second book.

## Picture a class and its instances

Python already has types including `str`, `list`, and `dict`. `class Book:` makes a new type named `Book`. Calling `Book()` creates an object of that type. An **attribute** is a value you read or assign with a dot, as in `first.title`. **Identity** answers whether two names refer to exactly the same object; the `is` operator asks that question.

```text
Book (class object)
  ├─ Book() → instance A ← first
  └─ Book() → instance B ← second
```

A class is like a rule for creating objects, while an instance is an object that has been created. This analogy has a limit: the class is itself an object in Python, so you can assign it another name and pass it to a function. Two calls to the same class create independent instances. Two names point to one instance only if you explicitly assign one name from the other.

## Object creation syntax

The shortest form is `class Book:` followed by an indented body. `pass` makes the body valid when nothing has been defined yet. Write `first = Book()` to create a new instance and give it the name `first`. The parentheses after `Book` matter: `Book` is the class object, while `Book()` is a new instance. Python executes the class body once when it runs the definition; calls to the class can happen many times later.

Assigning `first.title = "The Last Map"` places an attribute on instance `first`. Reading `first.title` retrieves that value. An empty class does not create `title` automatically; if you forget the assignment, reading it raises `AttributeError`. The next lesson introduces `__init__` so required state is present as soon as the instance is created.

## Run two instances and trace the names

```python
class Book:
    pass

first = Book()
second = Book()
first.title = "The Last Map"
second.title = "Winter Letters"
print(first.title)
print(second.title)
print(first is second)
```

```text
The Last Map
Winter Letters
False
```

The `class Book` line creates a class object and gives it the name `Book`. The two `Book()` calls create two distinct instances. Assigning `first.title` puts a string on the first instance; `second.title` puts a different string on the second. Each `print` reads from the named instance. The last line prints `False` because `is` checks identity, not whether the objects have the same class or the same attribute name.

| After the line | `first.title` | `second.title` | `first is second` |
| --- | --- | --- | --- |
| Two `Book()` calls | missing | missing | `False` |
| Assign title to first | `"The Last Map"` | missing | `False` |
| Assign title to second | `"The Last Map"` | `"Winter Letters"` | `False` |

The table separates two questions: “which object owns this attribute?” and “which names refer to that object?” Sharing a type does not mean sharing state.

## Variation: one instance with two names

If you assign `second = first`, Python gives the existing object another name. There is no second call to `Book()`:

```python
class Book:
    pass

first = Book()
first.title = "The Last Map"
second = first
second.title = "New Title"
print(first.title)
print(first is second)
```

```text
New Title
True
```

A change through `second` is visible through `first`, because both arrows lead to one instance. This is the same reference rule you saw with lists. Do not use `is` to ask whether two books have the same contents; it asks whether they are one object.

## Variation: the class is also a value

Passing a class to a function requires no special syntax. Here `factory` holds the same class object as `Book`, so calling it still makes a `Book` instance:

```python
class Book:
    pass

factory = Book
item = factory()
print(factory is Book)
print(type(item) is Book)
```

```text
True
True
```

`type(item)` returns the instance's class. Assigning `factory = Book` does not turn the class into an instance; only calling `factory()` creates the object. Later, passing a class as a value will let a function accept a way to make objects without knowing the particular class in advance.

## Three common mistakes

**Forgetting to create an instance.** The name `Book` refers to the class object, so assigning `Book.title` puts an attribute on the class, not on one book:

```python
class Book:
    pass

Book.title = "Shared Title"
print(Book.title)
```

```text
Shared Title
```

This runs, but `title` is now a class attribute shared through the class. If you mean to store a title for each book, create `book = Book()` and assign `book.title`. The class attribute lesson explains when shared state is actually intended.

**Reading an attribute that does not exist.** An empty class supplies no title by itself:

```python
class Book:
    pass

book = Book()
print(book.title)
```

```text
AttributeError: 'Book' object has no attribute 'title'
```

Fix this by assigning `book.title = "The Last Map"` before reading it. Over time, putting essential attributes in `__init__` is safer than hoping every caller remembers a later assignment.

**Confusing a name with a copy.** Assignment `second = first` does not copy the instance. If you change `second.title`, `first.title` changes too, as in the first variation. To get an independent object, call `Book()` again and give the new instance its own state. A suitable constructor makes this clearer.

## Limits of an empty class

`Book()` currently creates an instance without a title. An **invariant** is something you want to remain true of every valid instance, such as “every Book has a title.” An empty class does not protect that invariant. It also does not define value based equality: two distinct instances with the same title are not automatically equal. `is` remains `False`; with an empty class, `==` does not compare their contents either. The later equality lesson will let you choose that rule.

Not all data needs a class. If you only have a few temporary values and no related behavior, a dict may suffice. A class helps when several independent objects must follow one structure and operations belong with their state. `None` is not a `Book` instance; `None.title` raises an error. When a function can return `None`, the caller must check before reading an attribute.

## Summary

- `class Book:` defines a new type; `Book()` makes an instance of it.
- Each class call creates a separate object with its own identity and instance attributes.
- `second = first` gives one object another name; it does not make a copy.
- `Book` is the class object, while `Book()` is an instance: the parentheses change the meaning.
- An empty class does not ensure required attributes exist; design the initial state.

The next lesson uses `__init__` and methods so every `Book` has valid state when it is created, instead of assigning each attribute by hand.
