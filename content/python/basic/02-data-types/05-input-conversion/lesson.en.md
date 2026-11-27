---
schema_version: 1
title: "Input and Type Conversion"
description: "Read input and convert digit strings to integers."
---

# Input and Type Conversion

`input()` waits for one line from the user and returns a **string**. That remains true whether the line looks like a number or a word. The value `"12"` received from `input()` is still a `str` until you convert it to a numeric type.

Suppose you ask for a quantity and want to add three. On the screen, the line `12` that someone types looks like the number literal `12` in source code. The keyboard, however, supplies characters, and `input()` hands back text. Using `+` immediately may join strings or raise an error if you mix text with a number. This lesson draws a clear boundary: **read text, convert its type, then calculate**.

## The path of one input line

Picture each step as producing or using a particular object:

```text
keyboard "12" → input() → str "12" → int("12") → int 12 → 12 + 3 → 15
```

`input(prompt)` can display a question, but its returned value is still a string. `int(text)` tries to make an integer from text; `float(text)` tries to make a floating-point number. These operations are called **conversion** or **parsing**. They can fail when the text does not follow a format the constructor accepts. Successfully parsing a number also does not prove that the number satisfies your program's rules.

```python
text = "12"
print(type(text))
number = int(text)
print(type(number))
print(number + 3)
```

```text
<class 'str'>
<class 'int'>
15
```

`int()` attempts to create an integer from the supplied value. `float()` does the corresponding work for a floating-point number. Conversion is a separate step; Python does not perform it merely because you use `+`.

Trace the five lines. The first binds `text` to a string object. The second only inspects its type; it does not change that object. The third passes the string to `int()` and binds `number` to the resulting integer. The fourth confirms the new object's type. Finally, the program adds two integers and prints `15`. If you used `text` instead of `number` on the last line, Python would have to add a `str` to an `int` and would stop with `TypeError`.

## `input()` only hands back text

The prompt passed to `input()` tells the user what to enter. When they press Enter, the function returns the text they supplied, without the terminating newline. Python does not inspect the prompt to choose a type, nor does it automatically check whether the text looks numeric. Thus `age_text = input("Age: ")` returns a `str` if the user completes the input.

Adding two strings with `+` joins their text. `"12" + "3"` produces `"123"`, not 15. To add numbers, convert both values: `int("12") + int("3")`. Decide which type the operation needs *after* reading input and *before* calculating. Names such as `age_text` for the original and `age` for the converted integer make that boundary visible in code.

```python
print("12" + "3")
print(int("12") + int("3"))
```

```text
123
15
```

Both lines contain the same digit characters, but the first operates on strings and the second on integers after conversion. Look at quotation marks and calls to `int()` rather than guessing a type from the appearance of output.

## Read, then convert

This short program accepts two input lines, each containing a valid integer:

```python
first = int(input())
second = int(input())
print(first + second)
```

With input lines `12` and `3`, it prints `15`. At the innermost level, `input()` obtains a string; `int(...)` converts it to an integer; then `+` adds two integers. Read nested calls from inside outward.

| Step | `first` | `second` | What happens |
| --- | ---: | ---: | --- |
| first `int(input())` | 12 | not assigned | reads `12` and converts it to `int` |
| second `int(input())` | 12 | 3 | reads `3` and converts it to `int` |
| `print(first + second)` | 12 | 3 | adds numbers and prints `15` |

If you reverse the two input lines, `first` and `second` change values but addition yields the same sum. For subtraction, input order would matter. The table lets you see which statement consumes which line, rather than imagining `input()` reads all the text at once.

## Conversion has its own rules

`int()` accepts a plus or minus sign and some surrounding whitespace, so `int(" -7 ")` produces `-7`. But `int("7.5")` does not cut off the fractional part; it raises `ValueError` because that string is not a valid integer representation. `float("7.5")` is more suitable when a decimal part is needed. When conversion fails, ask what the actual text was and what format the constructor expected.

```python
print(int(" -7 "))
print(float("7.5"))
print(int("0"))
```

```text
-7
7.5
0
```

These are three variations of text format, not three real calls to `input()`. `int()` accepts a minus sign and surrounding whitespace; `float()` handles the decimal point; and a zero digit is still a valid integer. Predict the type of each printed value before running the code.

An empty string `""` and a string containing only spaces have no digits for `int()` to parse. A response such as `"twelve"` cannot be converted this way either. At this stage, you can observe `ValueError` to understand conversion's boundary. After branching and exception handling, your program can respond to invalid user input instead of simply stopping.

## Three errors and their corrections

An English word is not a valid integer representation for `int()`:

```python
print(int("twelve"))
```

```text
ValueError: invalid literal for int() with base 10: 'twelve'
```

Change the input to digit text such as `"12"`, or keep `"twelve"` as a string if the task truly needs a word. Later, after learning exceptions, you can catch invalid input instead of letting the script stop.

Text with a decimal point is not an integer literal either:

```python
print(int("7.5"))
```

```text
ValueError: invalid literal for int() with base 10: '7.5'
```

If you need the fractional part, use `print(float("7.5"))`. Do not assume `int()` will discard `.5` from this string. If you need an integer produced by rounding, define that rule separately.

Combining a string and an integer with `+` is an operation error rather than a parsing error:

```python
print("12" + 3)
```

```text
TypeError: can only concatenate str (not "int") to str
```

For numeric addition, use `print(int("12") + 3)`. For text joining, use `print("12" + "3")`. Those repairs have different meanings; choose according to the program's question rather than merely choosing a form that avoids an exception.

## A converted type still needs validation

Successful conversion only says the text can represent a number. It does not mean the number meets your task's requirements. `int("-3")` is valid, but `-3` still needs a separate check if a program requires a nonnegative quantity. Distinguish **parsing** text into a number from **validating** a domain rule. Those steps can fail for different reasons.

## Edge cases

When no input line remains, `input()` does not return an empty string; it raises `EOFError`. That differs from the user pressing Enter on a blank line: then `input()` returns `""`, and `int("")` raises `ValueError`. Text containing only spaces also lacks digits to parse. A traceback can show whether execution stopped in `input()` or `int()`.

## Remember

- `input()` returns one line as a string, however much the text resembles a number.
- `int()` and `float()` create numeric objects from valid text; using `+` does not call them automatically.
- String `+` joins text, while numeric `+` adds numbers; operand types decide the operation.
- `ValueError` reports failed conversion, `TypeError` an invalid type combination, and `EOFError` exhausted input.
- Successful parsing does not replace validation of the task's rules.

The next lesson introduces lists and tuples. You will place several values in a collection, but you still need to know each value's type and the operations it supports.
