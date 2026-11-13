---
schema_version: 1
title: "Getting to Know Python"
description: "Understand Python’s creator, purpose, uses, and learning path."
---

# Getting to Know Python

Before writing our first line of code, let us take a little time to understand the language we are about to learn.

Where did Python come from? Why create it when other programming languages already existed? What kinds of work can you do after learning it?

These questions give the lessons a purpose before you begin remembering commands.

## Python's creator

Python was created by **Guido van Rossum**, a Dutch programmer. He began developing it during the Christmas holidays of 1989 while working at CWI in the Netherlands. The first public release followed in February 1991.

Guido wanted a more convenient way to write programs for work on the Amoeba operating system. His experience with ABC supplied ideas he liked, but he wanted a flexible, extensible language that could interact with the system.

Python grew out of that practical need. [History in the Python documentation](https://docs.python.org/3/faq/general.html#why-was-python-created-in-the-first-place).

Notice the familiar pattern. There was work to do, existing tools were inconvenient for it, and someone sought a better approach.

You will encounter that pattern throughout learning. A few lines may initially suffice. As the work grows, clearer organization becomes necessary. New concepts will appear in response to those needs.

## What does learning a programming language involve?

Consider renaming photographs on your computer.

A handful can be renamed manually. Several thousand photographs that need names based on their capture dates would take much longer and invite mistakes.

You know what you want, but the computer cannot infer all the details from “organize these photos.” Where should it obtain the date? What should the name look like? What if two photos produce the same name?

**Programming expresses a way to solve a task as instructions a computer can execute.**

Python provides a language for writing those instructions. The written instructions are called **source code**.

```text
Task to solve
Rename photos by capture date
            │
            ▼
Procedure you determine
Read date → construct name → rename file
            │
            ▼
Python source code
Express that procedure using Python's rules
            │
            ▼
Computer execution
Files are renamed according to the instructions
```

Learning Python therefore involves both using the language and describing a task precisely enough for a computer to follow.

You do not need to process thousands of files immediately. We will start with smaller operations and gradually connect them.

## What can Python do?

Python is a general-purpose programming language. It supports work ranging from file processing and web applications to scientific computing. It includes a standard library and has community-developed libraries. Its open-source license also permits commercial use. [Python.org introduction](https://www.python.org/about/).

A few concrete situations make that scope easier to picture.

**Automating repeated work.** Each week, you might receive several report files, open each, extract information, and combine the results. A Python program can follow those rules again when next week's files arrive.

**Processing and analyzing data.** A transaction list may need checks for missing fields, monthly totals, or comparisons between product categories. Python can process the data needed to answer those questions.

**Building server-side website behavior.** A registration form needs its submitted information checked, stored, and answered. Python can implement that processing.

**Working with machine learning and AI tools.** Python can prepare data, use models, and build surrounding applications. Language knowledge is one part of the task; the problem also needs relevant domain knowledge.

You do not need to choose a specialization immediately. These paths share language foundations. We first learn to write clear Python and understand its behavior.

## Why is Python often readable?

Computers are not the only readers of source code. Colleagues, maintainers, and your future self also need to understand it.

Presentation affects how easily a program can be understood and changed. Here is a tiny example.

```python
print("Xin chào!")
```

```text
Xin chào!
```

`print` displays information. The quoted text is what we want to display; here it means “Hello.”

You do not need to memorize the syntax yet. Notice that a small request can be expressed in a short line with a recognizable purpose.

Larger programs must also show which statements belong together. Python uses indentation for grouping, which we will study with conditions and loops.

Readability does not mean arbitrary writing is accepted. Python has precise rules. A missing quotation mark or misplaced line can prevent execution. We will explain each rule where it becomes useful.

## Is Python the same as the software that runs it?

“Learning Python” usually means learning the language: how statements are written and what they mean.

Text in a file does not execute itself. Software must process and execute the source.

**CPython** is a widely used Python implementation and the one used in this course. Its name reflects that its core is written in C. Learning C is not required to use Python. [CPython glossary entry](https://docs.python.org/3.12/glossary.html#term-CPython).

```text
You write code using Python's rules
                  │
                  ▼
CPython processes and executes it
                  │
                  ▼
The program performs its work
Displaying, calculating, reading files...
```

This diagram distinguishes roles rather than showing every internal stage. The execution lesson will examine those stages.

For now, distinguish **the language used to write a program** from **the software used to run it**.

## You will encounter object-oriented programming

Python is described as supporting object-oriented programming. It supports other organizational approaches as well, so simple statements can come before more elaborate designs. [Language characteristics](https://docs.python.org/3/faq/general.html#what-is-python).

For example, an application managing accounts has separate information and permitted operations for each account. Object-oriented organization groups related information and behavior into understandable units.

A dedicated chapter will develop this approach. You do not need to design classes in the opening lesson.

Before that, we will explore data. Python objects have a **value**, a **type**, and an **identity**. These describe what data an object carries, what kind it is, and which particular object we mean. [Python data model](https://docs.python.org/3.12/reference/datamodel.html#objects-values-and-types).

This is an introduction to the terminology. The variables lesson will explain it with examples and reference diagrams.

## How will the course progress?

**Basic** begins with data, names, and running programs. Conditions then choose actions, loops repeat work, and functions group operations with a shared purpose.

**Intermediate** focuses on organization. Larger programs need modules, files, error handling, tests, and object-oriented design.

**Advanced** explores Python mechanisms more deeply: iterators, generators, `itertools`, resource management, decorators, and asynchronous programming with `asyncio`.

These names are a map, not a memorization list. Each topic begins with a concrete need before introducing its tool.

## Before the next lesson

Python began with Guido van Rossum's need for more convenient programming. Your own starting point can be small: a calculation, a check, or a repeated operation worth automating.

Next, we move from learning about the language to using it. First we retain a value under a name so later statements can reuse it. Then we put those statements in a file, run them with CPython, and read the result.
