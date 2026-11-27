---
schema_version: 1
title: "Names, Values, and Objects"
description: "Explain assignment and trace two names that refer to the same number."
---

# Names, Values, and Objects

The previous lesson introduced objects of different types. But if we write a value and leave it there, later lines need a way to refer to it. We bind a **name** to an object with `=`:

Suppose you need to display the same score at several points in a program. Writing `12` in each place seems quick, but when the score changes, you must find every copy. A name lets later lines refer to the current value with the same spelling. The key is to understand how Python binds that name to an object, especially when the name is assigned again.

## A model with one arrow

Picture each name as an arrow pointing to an object. The object has a value and type; the name is a way to find it. Assignment creates or redirects the arrow rather than fixing a type to the name forever:

```text
score ──→ 12 (int)
score = 15
score ──→ 15 (int)       12 → separate object
```

The middle line of the diagram is an instruction being executed. After it, Python uses `score` to find `15`. The diagram does not say that the object `12` was edited into `15`. With a number that cannot be changed in place, calculation produces a result object and a name can then refer to it.

```python
score = 12
print(score)
```

```text
12
```

Read the first line from right to left: Python creates or obtains the object `12`, then binds the name `score` to it. Here `=` means **assignment**, not comparison. `print(score)` finds the object referred to by `score` and displays its value.

The general syntax is `name = expression`. On the left is the name you want to use; on the right is a value or expression Python must evaluate first. `score = 12` binds a name to an integer object. `next_score = score + 1` first reads `score`, adds one, and only then binds `next_score` to the result. Reversing the two sides in source does not preserve the assignment's meaning.

## In what order does assignment happen?

In `new_score = score + 3`, Python evaluates the expression on the right first. It looks up the object referred to by `score`, performs the addition, and binds `new_score` to the result. If `score` has never been assigned, reading it raises `NameError`; the name on the left receives nothing. The same rule explains `score = score + 1`: the right side reads the old value, then the left side receives the new one.

## Two names can refer to one object

```python
score = 12
previous = score
score = 15
print(previous)
print(score)
```

```text
12
15
```

After `previous = score`, both names refer to the value `12`. The line `score = 15` binds only `score` to a new object; it does not search for and change every name that once referred to the old one. Binding a name again is called **rebinding**.

| After this line | `score` points to | `previous` points to |
| --- | ---: | ---: |
| `score = 12` | `12` | does not exist yet |
| `previous = score` | `12` | `12` |
| `score = 15` | `15` | `12` |

The table follows Python from top to bottom. `previous = score` reads the object of `score` *at that moment*. It does not create a formula that keeps following `score`. The final two `print()` calls therefore read different objects.

Mutable objects such as lists add another possibility: rebinding a name differs from modifying the shared object itself. We will try that when studying list copying. For now, trace which object each name refers to after every line, rather than imagining a name as a box containing a value.

## Two variations that make assignment clearer

In the first variation, a name is assigned using its own previous value. Python reads the right side first, so the final line displays a new result:

```python
level = 2
level = level + 1
print(level)
```

```text
3
```

There is no hidden operation meaning “increase the name.” The right side `level + 1` produces the integer 3; the left side binds `level` to that result object. The second variation shows that a name can later point to an object of another type:

```python
status = 2
print(type(status))
status = "ready"
print(type(status))
```

```text
<class 'int'>
<class 'str'>
```

Python allows this because each object owns its type. Still, do not change the meaning of a name halfway through if readers may assume `status` is a number on every line. When teaching or reading code, ask *which object does this name point to now?*

With a mutable list, two names may both observe a change inside the same object. That is different from redirecting one name to another object. The list-copying lesson will test both actions in code. Here we use numbers and strings to concentrate on rebinding.

## Reading `print()`

`print()` accepts one or more arguments and displays them. `print(score)` looks up the value through a name. `print("score")` displays the literal word `score`. The quotes determine whether Python performs a lookup. `print(score, previous)` displays both values on one line with a space between them by default. Printing an object does not change it.

```python
score = 12
print(score)
print("score")
print("Score:", score)
```

```text
12
score
Score: 12
```

The middle line prints a literal string. The last line passes two arguments, so `print()` places a space between them. When a value is text, literal text and a name's value can look identical on screen. Read the quotes in source instead of relying only on output.

## Three common mistakes

You read a name before binding it to an object:

```python
print(ticket_count)
```

```text
NameError: name 'ticket_count' is not defined
```

`print()` must read `ticket_count` immediately, but that name does not yet exist. Put `ticket_count = 12` before `print(ticket_count)`. A misspelled name can cause the same error; Python will not silently guess the name you intended.

You put a literal on the left of an assignment:

```python
12 = score
```

```text
SyntaxError: cannot assign to literal here. Maybe you meant '==' instead of '='?
```

Assignment needs a valid name on its left; the integer literal `12` cannot receive a new reference. Write `score = 12`. Reading the right side first is an evaluation rule, not advice to reverse the written sides.

You add objects whose types do not support addition together:

```python
score = 12
score = score + "3"
```

```text
TypeError: unsupported operand type(s) for +: 'int' and 'str'
```

`score` points to an `int`, while `"3"` is a `str`. Python does not quietly turn digits in a string into a number. To add three points, write `score = score + 3`. If you want to join text, you will learn how to build the appropriate string later. The error shows that the current object's type matters more than the appearance of its characters.

## Boundaries of rebinding

A name can point to `0`, an empty string `""`, or `None`. All three are valid objects; assigning one does not delete the name. When you later use the name in an operation, the current object's type still determines the result. An older name such as `previous` retains its reference from the time of assignment; it does not automatically recalculate when another name changes.

## Names help readers understand

Python distinguishes `score` from `Score`. Names usually use lowercase letters and underscores, as in `final_score`. A name that describes its value makes code easier to read later. In the practice task, you will keep an old score, calculate a new one, and print both. Tracing the two names shows which assignment produced a new value.

## Take into the next lesson

- `name = expression` evaluates the right side first and then binds the name on the left to the result object.
- Two names can refer to one object; rebinding one does not automatically rebind the other.
- Type belongs to an object, so a name may later refer to an object of another type.
- `print(name)` looks up an object; `print("name")` displays a string literal.
- `NameError`, `SyntaxError`, and `TypeError` reveal three distinct confusions: a name, syntax, or an operation.

The next lesson places these lines in a script that runs from start to finish. The order of assignment and `print()` calls will be easier to see in a complete file.
