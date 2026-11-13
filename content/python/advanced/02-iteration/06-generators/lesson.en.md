---
schema_version: 1
title: "Producing Values with yield"
description: "Write a generator that filters one record at a time."
---

# Producing Values with yield

## Produce values when a consumer needs them

A cleaning function could build millions of results before returning. If the caller needs only a preview or can process rows individually, that adds delay and retained data unnecessarily.

A **generator** yields one value and suspends while preserving its execution state. `yield` transfers a value and pauses; `return` ends execution.

```text
Call clean(lines) → generator, source not traversed yet
        ↓ next
Find valid row → yield value → suspend
        ↓ next
Resume after yield → find next value → suspend
        ↓ source exhausted
Generator finishes
```

The blank row is skipped. `" An "` becomes `"An"` and is handed to the caller. Mai is not processed until another request. This is demand-driven, or lazy, production.

A function containing `yield` is a generator function. Calling it creates the generator; consuming it executes the body.

## Follow one execution

```python
def clean(lines):
    for line in lines:
        value = line.strip()
        if value:
            yield value

rows = clean([" ", " An ", "Mai"])
print(next(rows))
print(next(rows))
```

```text
An
Mai
```

The first next skips the whitespace-only line and reaches An. At yield the function pauses. The next pull resumes from there and reads Mai.

## Observe when the generator body starts

A print at the start of the body shows that construction does not execute it immediately. Surrounding prints mark the first consumption step.

```python
def values():
    print("body starts")
    yield 10
    print("body resumes")
    yield 20

stream = values()
print("created")
print(next(stream))
print(next(stream))
```

```text
created
body starts
10
body resumes
20
```

`created` appears before `body starts`. The first request stops at `yield 10`; only the next resumes the body. Work and failures inside the generator occur during consumption, not necessarily construction.

## Results are not automatically replayed

A generator is an iterator and stays exhausted once consumed. To repeat processing, create one from a replayable source or store needed results. A fresh generator cannot restore an already exhausted underlying stream.

`(line.strip() for line in lines)` is a generator expression. Parentheses defer individual results, unlike a list comprehension. Wrapping it in `list(...)` consumes and stores everything again.

## Deferred work means deferred errors

A failing row usually raises when consumption reaches it. Successfully creating the generator does not validate all its data. Exception handling may need to surround iteration, not merely construction.

Suspended generators retain relevant local state and source references. Keep file sources open during consumption and close them deliberately rather than relying on garbage collection timing.

Next, `itertools` combines sources, selects portions, and batches results while retaining item-by-item processing.
