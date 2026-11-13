---
schema_version: 1
title: "Running Python and Reading Error Messages"
description: "Run a Python file and locate the error type, file, and line."
---

# Running Python and Reading Error Messages

In the last lesson, we wrote a scoring program. The player starts with `10` points and earns `5` more for a correct answer. You already know why these three lines give `15`.

```python
score = 10
score = score + 5
print(score)
```

Save them in a file named `score.py`. Your editor shows the code you wrote. To see `15`, run the file.

A terminal accepts commands that start programs. Install CPython 3.12 using the [Python.org installation resources](https://www.python.org/downloads/) if needed. A browser learning environment may provide a Run button instead; the following workflow describes local execution. Some systems use `python3`, or `py -3.12` on Windows, instead of `python`. Use the command selecting the intended installation. A command-not-found message concerns installation or command lookup before `score.py` executes.

## What happens when we run `score.py`?

Open a terminal in the directory containing `score.py` and enter this command.

```text
python score.py
```

The display shows:

```text
15
```

The two parts of the command have different jobs. `python` is the command that starts the software that runs Python. `score.py` is the file you give it.

**Python** is the language you used to write `score.py`. **CPython** is software that can run code in that language. When `python score.py` starts CPython, it reads the file, compiles the source into **bytecode**, and executes that bytecode in the same invocation.

Here, *compiling* means translating what you wrote into another form of instruction. For `score = score + 5`, the instructions need to find the current score, add `5`, and bind the result to `score`. Bytecode is the intermediate form CPython produces to perform those steps.

```text
python score.py
    ↓
CPython reads the source in score.py
    ↓
CPython compiles the source into bytecode
    ↓
CPython executes the bytecode
    ↓
print(score) displays 15
```

## When does separating compilation from execution help?

Suppose you change the scoring program and want to check a specific mistake. A place that expects the integer `20` receives the string `"20"` instead. In a Java program with a variable declared as `int`, compilation can catch that assignment error before the program reaches the output line.

Call the compiler when you want to check the source and produce a compiled version. Run that compiled version when you want to see what it does. You can also reuse it across runs.

**Java** is the language. In the two-command workflow, **`javac`** invokes the Java compiler. Successful compilation produces `Score.class`, which contains Java bytecode. **`java`** is the launch command. It starts the **JVM**, which loads the compiled class and runs the program.

```text
javac Score.java
    ↓
Check and compile the source
    ↓
Produce Score.class on success

java Score
    ↓
The JVM loads the compiled Score class
    ↓
Run the program and print the score
```

Suppose `Score.class` was compiled when the program printed `15`. Edit `Score.java` to print `20`, save it, and run `java Score`. The result is still `15`. You edited the source file, and the launch command loads the existing compiled class. To see `20`, run `javac Score.java` again and then run `java Score`.

With `python score.py`, if you change the bonus from `5` to `10` and save, the next run reads the revised source and prints `20`. A command that starts with the source is convenient when checking each edit. Java also has a source-file mode for this single-file example, `java Score.java`. Look at whether **the command you entered starts from source or from a compiled class**.

## You pressed Run. Where is `15`?

Return to the original Python program. This time you accidentally add an `s` on the last line.

```python
score = 10
score = score + 5
print(scores)
```

You will see a message like this. The path and position markers can vary.

```text
Traceback (most recent call last):
  File "score.py", line 3, in <module>
    print(scores)
NameError: name 'scores' is not defined
```

Start at the final line. `NameError` names the kind of error. The rest says Python looked for `scores` and could not find that name.

Now look for `score.py` and `line 3`. The first two lines use `score`, and the output line uses `scores`. Change it to `print(score)` and run it again. You should see `15`.

`print(scores)` is syntactically valid, so CPython can compile it. Only when that line runs does it need to look up `scores) and discover the name has never been bound.

The next time an error message looks long, **read the final line to find out what happened**, then **find the filename and line number to know where to look**. Next, we'll return to scoring and look at how Python handles integers like `15` and numbers with a fractional part like `7.5`.
