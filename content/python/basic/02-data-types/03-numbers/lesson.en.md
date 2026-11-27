---
schema_version: 1
title: "Integers, Floats, and Arithmetic"
description: "Use division to distinguish a quotient, complete groups, and a remainder."
---

# Integers, Floats, and Arithmetic

You have recognized `int` and `float` from their syntax. Now let us examine operations on numbers. Python uses `+`, `-`, and `*` in familiar ways. Division deserves a closer look because three operators answer different questions.

Suppose you have 19 tickets and want to divide them into groups of four. One answer is the exact quotient, `4.75`; another is four complete groups; a third is three tickets left over. One division symbol cannot express all three questions. Before choosing an operator, state *what the result is meant to represent*.

## A model of quotient and remainder

The two numbers in a division are the **dividend** and the **divisor**. With a positive divisor, floor division gives the count of complete groups and remainder gives what is left. An identity connects them and provides a way to check your work:

```text
dividend = divisor × quotient_floor + remainder
19       = 4       × 4              + 3
```

The syntax `a / b` asks for a float quotient; `a // b` asks for the quotient rounded downward; `a % b` asks for the remainder. These expressions use the same operands but answer different questions. `//` does not mean “divide twice,” and `%` is not the percentage sign here.

```python
total = 19
size = 4
print(total / size)
print(total // size)
print(total % size)
```

```text
4.75
4
3
```

`/` returns a quotient as a `float`. `//` performs **floor division**; with the positive numbers here, it counts complete groups. `%` returns the **remainder**, what is left after division. The results `4` and `3` agree with `19 = 4 * 4 + 3`.

Python executes the two assignments first, so both `total` and `size` have values when it reaches the first `print()`. It then performs each division independently. The `//` line does not round the previous line's `4.75` result; it reads `total` and `size` again, calculates a new value, and displays it. Use `//` when you need complete groups and `%` when you need the leftover amount.

## Three divisions answer different questions

Even exact division, `20 / 4`, gives `5.0`. `//` is floor division: it returns the greatest integer no larger than the real quotient. For positive numbers, “number of full groups” often describes it well. For negative numbers, floor is not the same as discarding a decimal part. `-19 // 4` is `-5`, because `-5` is the integer just below `-4.75`. The remainder `-19 % 4` is `1`, preserving `-19 = 4 * (-5) + 1`. For negative operands, rely on floor and the identity rather than carrying over an intuition from positive values.

Compare two variations. Exact division has a zero remainder; changing the dividend's sign moves floor toward the negative side:

```python
print(20 / 4, 20 // 4, 20 % 4)
print(-19 / 4, -19 // 4, -19 % 4)
```

```text
5.0 5 0
-4.75 -5 1
```

`print()` separates the values on each line with spaces. For a negative dividend, do not call `-5` “five full groups”; it is the result of the floor rule. A group interpretation is useful only when the problem and operands support it.

Dividing by zero is a separate boundary: `/`, `//`, and `%` raise `ZeroDivisionError` when the divisor is `0`. If the divisor is held in a name, inspect that name's current value before changing the calculation.

## Parentheses decide what happens first

As in arithmetic, `*` is evaluated before `+`. Parentheses can change that order:

```python
print(2 + 3 * 4)
print((2 + 3) * 4)
```

```text
14
20
```

Python evaluates the parenthesized expression first. If a result surprises you, break the expression into smaller steps instead of changing numbers until the output looks right.

Python evaluates parentheses first, then exponentiation `**`, multiplication and division, and finally addition and subtraction. Parentheses still help a reader see the intention. Compare `(19 + 1) // 4` with `19 + 1 // 4`: the first adds before floor division, while the second divides 1 before adding 19. Work through each part before running it.

## Watch the result's type

An operation may return a type different from its operands. `19 / 4` is a `float` even though both operands are `int`. In this example, `19 // 4` is an `int`. When studying numbers, predict both the **value** and the **type** of a result. For `8 / 4`, predict `2.0` of type `float`; `8 // 4` and `8 % 4` give `2` and `0` of type `int`. When a result surprises you, inspect the operator before changing operands.

## Representation has limits

`int` represents integers exactly, subject to available memory. `float` uses binary floating point, so many decimal fractions cannot be represented exactly. An expression such as `0.1 + 0.2` may not display exactly `0.3`. That is a representation property, not a faulty addition operation. Calculations that demand strict rounding need an appropriate representation; for now, recognize the limit of `float`.

```python
print(0.1 + 0.2)
print((0.1 + 0.2) == 0.3)
```

```text
0.30000000000000004
False
```

The second line checks equality; `==` compares, while `=` assigns. This result warns against using exact equality to assume two complex float calculations reached the same ideal value. For integer group calculations, the quotient–remainder identity remains an exact check.

## Three errors to recognize

With a zero divisor, none of the three division operators has a result:

```python
print(19 / 0)
```

```text
ZeroDivisionError: division by zero
```

Fix it by choosing a valid positive divisor, for example `print(19 / 4)`. When a divisor comes from input, a later program will need to check it before division. Replacing `/` with `//` does not solve division by zero.

If the divisor is a string, Python does not turn its digits into a number automatically:

```python
print(19 // "4")
```

```text
TypeError: unsupported operand type(s) for //: 'int' and 'str'
```

Write `print(19 // 4)` if the divisor is a number. You will study conversion of input text into numbers later. Checking each operand's type identifies this problem faster than trying different operators.

An expression without its second operand is not a complete calculation:

```python
print(19 +)
```

```text
SyntaxError: invalid syntax
```

Use `print(19 + 1)`, or remove `+` if you only want to print 19. A `SyntaxError` appears before Python can understand the source. A `TypeError` happens after valid source tries an operation on actual objects.

## What to carry forward

- `/` gives a float quotient; `//` gives floor division; `%` gives the remainder.
- With a positive divisor, `a = b * (a // b) + (a % b)` checks the result.
- Parentheses clarify evaluation order and may change an expression's value.
- Predict both value and type; float has representation limits.
- Zero division, mixing numbers with strings, and a missing operand cause different kinds of errors.

The next lesson works with strings. You will see that the same digit can be text, changing which operations are valid for the object.
