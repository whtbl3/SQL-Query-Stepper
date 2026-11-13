---
schema_version: 1
title: "Composing Objects"
description: "Change presentation by supplying a different object."
---

# Composing Objects

## One report can need several presentations

Displaying `Total: 60` instead of `60` does not change the calculation. Mixing formatting into every calculation spreads unrelated changes across the program.

A report can retain a separate formatting object and delegate to it. Organizing objects through other objects they contain or use is **composition**.

```text
Report
  └── formatter ──▶ Labeled
                         └── render(amount)
```

`Report` is not a kind of `Labeled`; it has a formatter. That relationship supports replacing a component without redefining what a report is.

Initialization stores the supplied formatter as `self.formatter`. `Report.render` forwards work to its `render` method. The creator chooses the component explicitly rather than forcing the report to infer configuration from global state.

## Follow one execution

```python
class Labeled:
    def render(self, amount):
        return f"Total: {amount}"
class Report:
    def __init__(self, formatter):
        self.formatter = formatter
    def render(self, amount):
        return self.formatter.render(amount)
print(Report(Labeled()).render(60))
```

```text
Total: 60
```

With Report(Labeled()), self.formatter holds the Labeled object. A call to report.render(60) goes through Report to Labeled.render. A replacement still receives the call through render(amount).

## Replace formatting without changing the report

A second formatter returns only the number as text. Both share the `render(amount)` contract, so the report needs no concrete-class selection branch.

```python
class Plain:
    def render(self, amount):
        return str(amount)

class Labeled:
    def render(self, amount):
        return f"Total: {amount}"

class Report:
    def __init__(self, formatter):
        self.formatter = formatter

    def render(self, amount):
        return self.formatter.render(amount)

print(Report(Plain()).render(60))
print(Report(Labeled()).render(60))
```

```text
60
Total: 60
```

The supplied component changes the output; `Report.render` stays unchanged. A third compatible formatter can be added while preserving the string-returning contract.

## Follow the call across objects

`Labeled()` creates the formatter. `Report(Labeled())` supplies it to a report. `.render(60)` reaches the report first, then the formatter, and the returned string travels back to the print call.

Another formatter can substitute if it provides compatible `render(amount)` behavior and a suitable string result. Matching a method name alone is insufficient; the behavioral interface matters.

## Small, meaningful responsibilities

Do not turn every line into a class. Formatting is separated because it can vary independently. One fixed output format may need only a function.

A component should specify inputs, results, and state changes. A `render` that sometimes returns text and sometimes merely prints would be difficult to use consistently.

Tests can supply a simple predictable formatter to inspect delegation. That is easier when the report receives its component rather than constructing it deep inside a method.

Composition expresses “has a.” The next lesson examines inheritance for an “is a kind of” relationship.
