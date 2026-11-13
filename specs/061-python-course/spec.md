# Spec 061: The Python course
Status: Done (Basic, Intermediate, Advanced published) · Intent: chat 2026-11-13 ("tạo các khóa học Python… mục lục, giới thiệu chương, theo chủ đề và sắp xếp thứ tự học") · Author: Claude

## Problem
The app teaches SQL only. The author delivered a Python course (imports/chalkline-python-vi-en.zip,
`python-authoring-proposal-v1`: 48 bilingual lessons, Basic 17, Intermediate 16, Advanced 15,
each with one quiz question and one stdin→stdout program), but nothing could load, show,
run or grade Python.

## Outcome
Home shelves Python Basic, Intermediate and Advanced. Each course's contents introduce the
course (what it is, what to have done first), then its chapters by topic in learning order,
each with its introduction, and each lesson with its aim and study time. A lesson is read
(VI | EN), its quiz answered, then its program written: **Run** executes it in the browser
(Pyodide, CPython 3.12) on any input; **Submit** grades it on the server on the public
example and hidden tests. Progress, Continue, sign-in gating (Basic open, the others after
signing in) work as for SQL.

## How it works
- **Content** `content/python/` (Python Content v1, `backend/sqlstepper/python_contract.py`),
  loaded by `python_content.py`: curriculum.json → chapter.json → lesson.md/.en.md,
  exercises(.en).json, quizzes(.en).json, starter.py. The loader refuses a lesson missing
  from its chapter, duplicate IDs (chapters have their own namespace), order clashes,
  missing prerequisites, cycles, a published lesson needing a draft, a translation that
  differs in shape (`check_translation`, plus stdin and public example), activity markers,
  and a starter.py that is not the exercise's starter_code.
- **Import** `scripts/import_python_package.py <unzipped> --publish`: `format:
  python-authoring-proposal-v1` → `schema_version: 1`, status → published; keys and reference
  solutions → `private/grading/python/<lesson>/` (never public; the bundle check refuses
  `expected_stdout` and `reference_solution`).
- **Frontend** the Python index rides in `virtual:chalkline-content` beside SQL's; lesson
  bodies load on open as SQL's do. `PYTHON_COURSES` (curriculum.ts) are courses
  `python-basic|intermediate|advanced`; `COURSES`/`UNITS` stay SQL's. The lesson page,
  quiz and practice deck are the SQL ones; a `python_code` exercise renders
  `PythonExercise.tsx` (CodeMirror python editor, Input box, output, test list).
- **Run** `pythonRunner.ts` + `python.worker.ts`: Pyodide 0.27.7 from jsDelivr in a worker,
  `python-prelude.py` runs the program as main.py with the given input, CPython-like
  tracebacks and exit codes, 64 KB output cap, 10 s (the worker is ended and restarted).
  `asyncio.run` gets a synchronous loop (browsers without WebAssembly stack switching).
- **Grade** `POST /api/python/grade {lesson_id, exercise_id, code, lang}` →
  `{status, message, cases}`; the example case comes with its input, expected and actual
  output; a hidden case only passed/failed and why. Two programs at a time, 8 waiting, then
  503. Quiz questions go through `/api/content/quiz/grade` with the Python keys.
- **Sandbox** `python_runner.py`: bubblewrap (all namespaces unshared, no network, read-only
  /usr, a 16 MB /tmp, cleared environment, capabilities dropped) under rlimits (3 s CPU,
  512 MB, 64 KB files, 64 fds, a process cap), 5 s wall clock. `CHALKLINE_PYTHON_SANDBOX=
  rlimit` (limits only, no isolation) is for tests and local development only; without
  bwrap the server answers "unavailable" and never runs a program unsandboxed.
  `deploy/python-sandbox.sh` installs bwrap and python3.12 and, on Ubuntu 24.04, an
  AppArmor profile that lets bwrap create user namespaces.

## Acceptance criteria
- [x] 48 lessons validate; every reference solution passes every case on the server
      (rlimit and bwrap, Ubuntu 24.04 container) and in Pyodide (102/102); no starter passes.
- [x] Contents: course intro, chapter number + intro, lesson aim and time, in VI and EN.
- [x] Practice: Run shows output, errors and timeouts; Submit shows the example's diff and
      hidden tests without their data; solving marks the step done.
- [x] Sandbox: no files of the server, no network, CPU/memory/output/fork limits.
- [x] `make check` and the e2e suite (python-course.spec.ts) pass against the baseline.

## Decisions
- Run in the browser, grade on the server (user, 2026-11-13): the VM's one worker is not
  spent on every Run, and hidden tests and solutions never reach the browser.
- Publish all three levels at once (user, 2026-11-13); the English text is not yet reviewed
  by a second person (package README).
- The knowledge map (SELECT's clauses) is SQL's alone; a Python course shows its contents.
- Quiz prompts, options and feedback set `backticked` text as code (SQL quizzes have none).
