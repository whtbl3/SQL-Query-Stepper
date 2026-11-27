---
schema_version: 1
title: "Recognizing Types From Value Syntax"
description: "Distinguish similar-looking values and check their types with type()."
---

# Recognizing Types From Value Syntax

In the previous lesson, you met the core data types. Now look closely at how Python reads a value. Changing just a quotation mark or bracket can create an object of another type.

Imagine a note showing a ticket count of `18` and a label printed on a ticket as `"18"`. To a reader, both contain the same two digits. Python needs to know which is a number for arithmetic and which is text to display as written. If you only inspect what appears on the screen, you can miss that distinction. Read the syntax that created the value, then check the type of the object.

## From source characters to an object

A **literal** writes a value directly in source code, as in `18`, `"18"`, or `[18]`. Python reads those characters, creates an **object** with a value, and assigns the object a **type**. Picture the path like this:

```text
source → literal → object/type → operation
 "18"  →  str object       → len("18")
  18   →  int object       → 18 + 1
```

This model explains why `type()` does not turn a value into another type. It reports the type of an object that already exists. Turning a string of digits into a number is a separate operation, taught later. For now, recognize which object was created *before* asking what you can do with it.

## Syntax makes the value

When Python reads a literal, it follows the characters in the source code. It does not infer the programmer's later intention. `5` and `5.0` may compare equal numerically, but the first is an `int` and the second a `float`. `"5"` is a `str`; its digit does not take part in arithmetic until you explicitly convert it. Keep two questions separate: how was this value written, and what will the program do with it later?

Display can hide a type difference. `print("5")` and `print(5)` both show the character 5. That output alone cannot tell you which object was used. `type()` reports the object's type, while `print()` chooses a readable display.

## Quotation marks change the type

Before reading the results, predict what `type()` will return for each line:

```python
>>> type(42)
<class 'int'>
>>> type("42")
<class 'str'>
>>> type(42.0)
<class 'float'>
```

`42` is an integer. Quotation marks turn `"42"` into a string; the period in `42.0` creates a floating-point number. Python does not guess your intent from characters inside a string. It reads the syntax you actually wrote.

## Brackets matter too

The same two strings can appear in different collections:

```python
>>> type(["red", "blue"])
<class 'list'>
>>> type(("red", "blue"))
<class 'tuple'>
>>> type({"red", "blue"})
<class 'set'>
>>> type({"first": "red", "second": "blue"})
<class 'dict'>
```

Square brackets create a list. Values separated by commas inside parentheses form a tuple. Curly braces around separate elements create a set; key–value pairs with a `:` create a dict.

For an empty collection, do not guess from curly braces:

```python
>>> type({})
<class 'dict'>
>>> type(set())
<class 'set'>
```

## The comma creates a tuple

With one element, `(7)` is simply the expression `7` grouped by parentheses. Its type is still `int`. A one-element tuple needs a comma: `(7,)`. Likewise, `()` is an empty tuple, while `[]` is an empty list. The punctuation, rather than the apparent contents, determines the type.

Curly braces have one special case. `{}` creates an empty dict; use `set()` for an empty set. With contents, the colon distinguishes a dict pair from a set element. `{"red"}` is a set containing one string. `{"color": "red"}` is a dict with one key and one value.

## Special values

`True`, `False`, and `None` need no quotation marks. They are values already defined by Python:

```python
>>> type(True)
<class 'bool'>
>>> type(None)
<class 'NoneType'>
>>> type("True")
<class 'str'>
```

`"True"` has quotation marks, so it is still a string. This is a useful habit when reading code: look at the punctuation around a value, not just the letters inside it.

## Read a small program from top to bottom

At the interactive prompt, you saw `type()` return a type object. In a script, `print()` can display that result. Run these five lines in order:

```python
print(type(18))
print(type("18"))
print(type([18, 20]))
print(type((18, 20)))
print(type(None))
```

```text
<class 'int'>
<class 'str'>
<class 'list'>
<class 'tuple'>
<class 'NoneType'>
```

On the first line, Python creates the integer object `18`, passes it to `type()`, then gives the resulting type to `print()`. The second line differs only by quotation marks and therefore reports `str`. Lines three and four contain the same two numbers, but their brackets choose different collections. The last line shows that `None` is also an object, rather than a blank place in the source. For nested calls, read from the innermost parentheses outward: create the value, ask for its type, then display it.

Small changes are enough to change the result. Make predictions before looking at the output:

```python
print(type(18.0))
print(type((18)))
print(type((18,)))
print(type({"color": "blue"}))
print(type({"blue", "green"}))
print(type(set()))
```

```text
<class 'float'>
<class 'int'>
<class 'tuple'>
<class 'dict'>
<class 'set'>
<class 'set'>
```

Adding `.0` turns the integer literal into a float literal. A comma inside parentheses creates a one-element tuple. Inside curly braces, `:` marks a dict key–value pair; without it, the elements form a set. `set()` is a constructor call that creates an empty set because `{}` is reserved for an empty dict. These are variations in the *syntax that creates the object*; `print()` itself has not changed.

## Three common mistakes when checking types

The first mistake is leaving a quotation mark open. This line cannot create a string, so Python stops before calling `type()`:

```python
print(type("red))
```

```text
SyntaxError: unterminated string literal (detected at line 1)
```

Correct it to `print(type("red"))`: the pair of quotes surrounds the text, and `type()` returns `str`. A closing parenthesis cannot replace a closing quote.

The second mistake is omitting the quotes entirely:

```python
print(type(red))
```

```text
NameError: name 'red' is not defined
```

Without quotes, Python reads `red` as a *name* the program has not created. You will learn names in the next lesson. If you mean text, write `print(type("red"))`. This differs from the first error: the syntax is valid, but Python cannot find the object to which the name `red` should refer.

The third mistake is assuming every built-in function works with every type:

```python
print(len(18))
```

```text
TypeError: object of type 'int' has no len()
```

`len()` needs an object with a length, such as a string or list. The integer `18` has no character count in that sense. Use `print(len("18"))` if you want the two-character length of a string. If you want arithmetic with 18, keep it as an `int` and choose a numeric operation. Reading the type first helps separate those goals.

## What to keep

- The syntax of a literal determines the object created; its type determines valid operations.
- `type(value)` checks a type. It does not convert the value into another type.
- Quotes make a string, a decimal point makes a float, and a comma makes a one-element tuple.
- `:` distinguishes dict key–value pairs from set elements; `set()` makes an empty set.
- `print()` can display different objects identically, so output alone cannot establish a type.

The next lesson gives these objects **names** so you can use their values again. You will then distinguish a value, an object, and the name that refers to that object.
