---
schema_version: 1
title: "Python and Its Core Data Types"
description: "Meet Python’s creator and explore objects, built-in functions, and the types you will see from the start."
---

# Python and Its Core Data Types

Python was created by **Guido van Rossum**. He began developing it in late 1989 and named it after the comedy show *Monty Python’s Flying Circus*.

C, C++, and many other programming languages already existed. Java, JavaScript, and others followed. Each language has its own rules for representing data. In C or C++, programmers often have to manage more of the details of how data is arranged in memory. Python provides many common types from the start, so we can begin with the data we want to work with.

Before writing a program, let’s see how Python understands the values we write.

## Objects and types

Look at these two values:

```python
42
"hello"
```

Both are **objects**. But `42` is a number, while `"hello"` is text. Python records that difference in each object’s **type**. A type determines which operations an object supports.

We can ask Python with the built-in function `type()`:

```python
>>> type(42)
<class 'int'>
>>> type("hello")
<class 'str'>
```

The results tell us that `42` has type `int` and `"hello"` has type `str`. Python does not require a type declaration before you write a value; it tracks the object’s type as the program runs. Recognizing the types Python already provides is therefore an important first step.

Keep a small model in mind. Characters in source code create an object; the object's type determines which operations are valid. Similar-looking characters can make Python create different objects:

```text
42       → int object → arithmetic
"42"     → str object → text operations
[42]     → list object → collection operations
```

The arrows do not mean Python automatically converts `"42"` to `42`. They show three spellings that create objects with three different types. Later, when you meet an error, your first question can be: what object does Python have, and does its type support the operation you requested?

## Built-in functions are ready to use

`type()` is a **built-in function**: you can call it without defining it yourself. To call a function, write its name and put the information you want to pass between parentheses. In `type(42)`, the object `42` is passed to `type()`.

You will encounter these three built-in functions in the first lessons:

| Function | What it does | A call |
| --- | --- | --- |
| `type()` | Returns an object’s type | `type("hello")` |
| `print()` | Displays a value | `print("hello")` |
| `len()` | Returns a number of characters or elements | `len("hello")` |

Look at what `len()` and `print()` produce:

```python
>>> len("hello")
5
>>> print("hello")
hello
```

If you enter `"hello"` by itself at the interactive prompt, Python shows a representation of the string, including quotation marks. `print()` displays its contents, so its output has no quotation marks. `len()` does not work on every object: `len(42)` raises an error because an integer has no length in that sense. Built-in functions are available, but each call must still make sense for the object’s type.

## Numbers: `int` and `float`

`int` represents an **integer**, a number without a fractional part. `float` represents a **floating-point** number. Python uses a period to write its fractional part.

```python
42       # int
-15      # int
42.0     # float
-15.75   # float
```

`42` and `42.0` may represent the same quantity, but Python creates objects of different types. Some decimal values cannot be stored exactly as a `float`; we will return to this when we study arithmetic.

## Strings: `str`

A **string** is a sequence of characters with type `str`. Single or double quotation marks tell Python that we are writing a string:

```python
"hello"
'Python'
"42"
```

The quotation marks matter: `42` is an `int`, while `"42"` is a `str` containing two characters. Python does not treat a string as a number just because its contents look like digits. `""` is an **empty string**. It contains no characters but still has type `str`.

## Lists and tuples

A **list** holds several elements in order and is written with square brackets:

```python
["red", "green", "blue"]
```

A list keeps repeated values when they appear more than once. It is also a **mutable type**: after creating a list, we can change its elements.

A **tuple** also holds elements in order. It is commonly written with parentheses:

```python
("red", "green", "blue")
```

A tuple permits repeated values, but it is **immutable**: we cannot replace an individual element after the tuple has been created. Lists and tuples are therefore not two spellings for the same type.

## Dictionaries and sets

A **dictionary**, or `dict`, contains **key–value** pairs:

```python
{"first": "red", "second": "blue"}
```

In `"first": "red"`, `"first"` is the key and `"red"` is the value. A dict is a **mapping**: each key is associated with a value. Keys must be unique within a dict. A dict is mutable, so its pairs can change.

A **set** is a collection that keeps no duplicate elements:

```python
{"red", "green", "blue"}
```

A set offers no position for reading an element by index as a list or tuple does. Both dicts and sets may use curly braces, but dicts have a `:` between keys and values. On its own, `{}` creates an **empty dict**. Use `set()` for an **empty set**.

## Boolean, `None`, and file objects

`bool` has exactly two values: `True` and `False`. These are **truth values**, and their initial letters must be capitalized.

`None` is a special value representing **the absence of a value**. Its type is `NoneType`. It differs from the number `0`, the empty string `""`, and `False`: those values belong to different types.

When Python opens a file, it returns a **file object** through which the program works with the open file. The file object is neither the filename nor the complete contents of the file. The built-in function `open()` creates that connection. We will study reading, writing, and closing files later.

## The complete map

| Type | Example spelling | Remember |
| --- | --- | --- |
| `int` | `42` | Integer, no fractional part |
| `float` | `42.5` | Floating-point number |
| `str` | `"hello"` | Sequence of characters |
| `list` | `["red", "blue"]` | Ordered and mutable |
| `tuple` | `("red", "blue")` | Ordered and immutable |
| `dict` | `{"first": "red"}` | Contains key–value pairs |
| `set` | `{"red", "blue"}` | Keeps no duplicate elements |
| `bool` | `True` | Has only `True` and `False` |
| `NoneType` | `None` | Represents the absence of a value |
| File object | Returned when opening a file | Used to work with an open file |

## What to remember before writing more code

- Guido van Rossum created Python; it supplies many types for representing data.
- Each value you write creates an object with a type, and the type determines valid operations.
- `type()`, `print()`, and `len()` are built-in functions; availability does not make them valid on every object.
- Numbers, strings, collections, `bool`, `None`, and file objects serve different kinds of data.
- Quotes, brackets, and `:` can change the object's type even when contents look similar.

Now, when you see a value, you have a first question to ask Python: what type of object is this? In the next lesson, you will inspect values that look deceptively similar and check your predictions with `type()`.
