---
schema_version: 1
title: "Composing Objects"
description: "Change presentation by supplying a different object."
---

# Composing Objects

A class need not do every job itself. **Composition** means one object holds or uses another object to complete its behavior. Read this as a “has a” relationship: a `Report` has a formatter, rather than a `Report` being a kind of formatter.

## Give a job to the right object

```python
class UpperFormatter:
    def format(self, text):
        return text.upper()

class Report:
    def __init__(self, title, formatter):
        self.title = title
        self.formatter = formatter

    def heading(self):
        return self.formatter.format(self.title)

report = Report("Weekly notes", UpperFormatter())
print(report.heading())
```

```text
WEEKLY NOTES
```

`Report.heading()` does not know the capitalization rule itself. It calls a method on the object supplied as `formatter`. Another formatter with `format(text)` could change presentation without changing the rest of `Report`.

**Encapsulation** keeps internal decisions behind a clear interface. The caller needs to know what `heading()` returns, not every formatting step. A leading `_` on an attribute is a convention marking internal use, not a security barrier.

This is also a time to think about a class's responsibilities. **Single Responsibility** asks whether one class has too many reasons to change; `Report` need not both hold content and implement every formatting style. **Interface Segregation** reminds us to require only methods a collaborator really needs — here `format()`, not a large interface.

Composition is not automatically right for every design. It helps when two parts have distinct responsibilities and replacing one part has clear meaning. The next lesson introduces a different relationship: a subclass is a variation of its parent class.

## Report needs a small contract with its formatter

`Report` need not know the formatter's class; it only calls `format(text)` and expects a suitable string. In Python, an object with the needed method can participate without inheriting from a shared base class. This way of thinking is often called **duck typing**. A formatter that uppercases, one that adds an underline, or one that leaves text alone can each be supplied to `Report` if they honor `format(text)`. Replacing the formatter at construction changes behavior while `Report.heading()` remains the same.

If the formatter has no `format`, an error appears when `heading()` calls it. You could check early in the constructor, but weigh whether the check adds complexity beyond this small contract. A `Report` test can supply a simple formatter returning a known string, then verify that `heading()` uses it correctly. Such a test focuses on `Report`'s responsibility without depending on every detail of `UpperFormatter`. Composition separates parts that change independently and lets you assemble them at a clear location.

## Encapsulation promises a way to use an object

When callers use `report.heading()`, they rely on the method's result, not the name of the attribute holding its formatter. If the class later changes how it stores the formatter while `heading()` returns the same result, callers need no edits. That is the value of encapsulation: a stable interface between users of an object and its implementation. A leading underscore in `_formatter` can signal an internal detail, but Python still permits access; the rule is mainly maintained by programmers respecting the interface.

**Single Responsibility** does not mean that each class has only one method. It asks what kinds of changes require editing the class: formatting rules belong to the formatter, while content and heading construction belong to `Report`. **Interface Segregation** reminds us that `Report` only needs `format`, rather than requiring a formatter to offer many unused methods. If `Report` implements every formatting style with `if` branches, each new style brings another edit to it. If formatting is truly fixed and used only once, a separate class may be unnecessary. Let actual responsibilities and likely changes guide the choice.
## Variation: replace the formatter without editing Report

Define another object with the same `format(text)` method. No line in `Report` needs to change:

```python
class PlainFormatter:
    def format(self, text):
        return text

class BracketFormatter:
    def format(self, text):
        return f"[{text}]"

class Report:
    def __init__(self, title, formatter):
        self.title = title
        self.formatter = formatter

    def heading(self):
        return self.formatter.format(self.title)

print(Report("Weekly notes", PlainFormatter()).heading())
print(Report("Weekly notes", BracketFormatter()).heading())
```

```text
Weekly notes
[Weekly notes]
```

`Report` depends on a small interface: `format` takes a string and returns a string. The formatter classes need not inherit from the same base class. This is duck typing: use an object according to the behavior it offers. If `Report` needs another method, the contract must be updated explicitly.

## Variation: change a collaborator at runtime

Composition does not require a collaborator to stay fixed. Here a report holds one formatter, then receives another:

```python
class Formatter:
    def __init__(self, prefix):
        self.prefix = prefix

    def format(self, text):
        return self.prefix + text

class Report:
    def __init__(self, title, formatter):
        self.title = title
        self.formatter = formatter

    def heading(self):
        return self.formatter.format(self.title)

report = Report("Notes", Formatter("A: "))
print(report.heading())
report.formatter = Formatter("B: ")
print(report.heading())
```

```text
A: Notes
B: Notes
```

`heading()` reads `self.formatter` on every call, so changing the reference changes later behavior. If callers should not replace it directly, the class can hold `_formatter` and expose a replacement method with validation. The underscore is still only a convention.

## Three common mistakes

**Providing an object without the method.** The constructor only stores a reference; the error appears when `heading()` needs `format`:

```python
class Report:
    def __init__(self, formatter):
        self.formatter = formatter

    def heading(self):
        return self.formatter.format("Notes")

print(Report(None).heading())
```

```text
AttributeError: 'NoneType' object has no attribute 'format'
```

Supply a formatter with `format(text)`, or reject `None` early in the constructor if it can arise from input. A small contract is still a contract: the caller must supply an object that satisfies it.

**Returning the wrong type from a formatter.** `heading()` expects a string. If a formatter returns an integer, later string concatenation fails:

```python
class NumberFormatter:
    def format(self, text):
        return 7

class Report:
    def __init__(self, formatter):
        self.formatter = formatter

    def heading(self):
        return "Heading: " + self.formatter.format("Notes")

print(Report(NumberFormatter()).heading())
```

```text
TypeError: can only concatenate str (not "int") to str
```

Make the formatter return a string or change the contract if numbers are actually valid. Checking the collaborator's **result** matters as much as checking whether its method exists.

**Making a new formatter on every call.** If `heading()` calls `UpperFormatter().format(...)` itself, the formatter passed to the constructor is ignored. The code may run, but behavior cannot be substituted. Use `self.formatter.format(self.title)` to call the given object. A test with `BracketFormatter` catches this even if `UpperFormatter` seems to give reasonable output.

## Edge cases and limits

An empty title still produces output according to the formatter. If a report must have a title, validate it in `Report.__init__`. A formatter can hold its own state, so two reports using the **same formatter instance** may affect each other if that state changes. Create separate formatters or use a formatter without changing state when independence matters. Composition adds another call path; for one tiny fixed rule, a plain function may suffice. Separate objects when responsibility or replacement makes the design clearer.

## Summary

- Composition lets one object hold or use another to perform behavior.
- Define a small interface in terms of the method and result a collaborator must provide.
- Passing a collaborator into the constructor changes behavior without editing the main class.
- Check for missing methods, wrong result types, and unintended shared state.
- Encapsulation keeps callers dependent on public methods rather than formatter storage details.

The next lesson looks at inheritance, where the relationship is “is a kind of” instead of “has a collaborator.”
