"""The Python course (spec 061): its content, its keys, the sandbox runner and grading."""

import asyncio
import json
import sys

import httpx
import pytest

from sqlstepper import auth, python_runner
from sqlstepper.app import app
from sqlstepper.content_system import ContentError
from sqlstepper.python_content import CONTENT, load_python
from sqlstepper.python_grading import (
    GRADING_DIR,
    check_keys,
    grade_program,
    load_python_keys,
    quiz_keys,
    reference_code,
)
from sqlstepper.python_runner import run_python
from sqlstepper.quiz_grading import grade_quiz, validate_keys


@pytest.fixture(autouse=True)
def local_sandbox(monkeypatch):
    # bwrap is the server's sandbox; tests run the same limits without it.
    if not python_runner.shutil.which("bwrap"):
        monkeypatch.setenv("CHALKLINE_PYTHON_SANDBOX", "rlimit")
    if sys.version_info[:2] == (3, 12):
        monkeypatch.setenv("CHALKLINE_PYTHON_BIN", sys.executable)
    python_runner.interpreter.cache_clear()


@pytest.fixture(scope="module")
def index():
    return load_python()[0]


@pytest.fixture(scope="module")
def keys():
    return load_python_keys()


def test_three_levels_in_learning_order(index):
    assert [level["id"] for level in index["levels"]] == ["basic", "intermediate", "advanced"]
    counts = {
        level: sum(1 for lesson in index["lessons"] if lesson["level_id"] == level)
        for level in ("basic", "intermediate", "advanced")
    }
    assert counts == {"basic": 19, "intermediate": 21, "advanced": 23}
    assert len(index["chapters"]) == 19
    # Each lesson after the first needs the one before it: the path is one line.
    ids = [lesson["id"] for lesson in index["lessons"]]
    for before, lesson in zip(ids, index["lessons"][1:], strict=False):
        assert lesson["prerequisites"] == [before]
    assert all(lesson["status"] == "published" for lesson in index["lessons"])


def test_every_lesson_is_bilingual_and_public_data_has_no_answers(index):
    for lesson in index["lessons"]:
        assert lesson["en"]["title"] and lesson["en"]["blocks"]
        assert lesson["slug"].startswith("python/")
    public = json.dumps(index, ensure_ascii=False)
    for secret in ("correct_option_id", "wrong_option_reasons", "expected_stdout", '"cases":'):
        assert secret not in public


def test_keys_fit_the_lessons(index, keys):
    assert check_keys(index, keys) == []
    validate_keys(index, quiz_keys(index, keys))


def test_loader_refuses_a_lesson_missing_from_its_chapter(tmp_path):
    import shutil

    shutil.copytree(CONTENT, tmp_path / "python")
    stray = tmp_path / "python/basic/01-intro/99-stray"
    shutil.copytree(tmp_path / "python/basic/01-intro/01-bien-va-print", stray)
    with pytest.raises(ContentError, match="Missing lesson reference"):
        load_python(tmp_path / "python")


def test_every_reference_solution_passes_its_cases(index, keys):
    for lesson in index["lessons"]:
        for exercise in lesson["exercises"]:
            code = reference_code(lesson["id"], keys[lesson["id"]], exercise["id"])
            result = grade_program(index, keys, lesson["id"], exercise["id"], code, "en")
            assert result["status"] == "correct", (exercise["id"], result)


def test_the_starter_code_is_not_already_right(index, keys):
    for lesson in index["lessons"]:
        for exercise in lesson["exercises"]:
            result = grade_program(
                index, keys, lesson["id"], exercise["id"], exercise["starter_code"]
            )
            assert result["status"] == "incorrect", exercise["id"]


def test_a_hidden_case_is_never_shown(index, keys):
    lesson = "python-basic-variables"
    exercise = f"{lesson}-ex-01"
    # Right on the public example only.
    code = "input(); input()\nprint(10)\nprint(15)\n"
    result = grade_program(index, keys, lesson, exercise, code, "en")
    assert result["status"] == "incorrect"
    assert result["cases"][0] == {
        "public": True,
        "passed": True,
        "stdin": "10\n5\n",
        "expected": "10\n15\n",
        "stdout": "10\n15\n",
        "stderr": "",
    }
    assert result["cases"][1] == {
        "public": False,
        "passed": False,
        "reason": "printed something else",
    }
    assert "0\n0" not in json.dumps(result)


def test_runner_limits():
    assert run_python("print(input()[::-1])", "abc\n").stdout == "cba\n"
    assert run_python("while True: pass", "").status == "timeout"
    assert run_python("print('x' * 10**6)", "").status == "output_limit"
    assert run_python("a = bytearray(10**10)", "").status == "memory"
    error = run_python("raise ValueError('bad')", "")
    assert error.status == "error" and "ValueError: bad" in error.stderr
    environment = run_python("import os; print(sorted(os.environ))", "").stdout
    assert "CHALKLINE" not in environment and "SECRET" not in environment


@pytest.mark.skipif(not python_runner.shutil.which("bwrap"), reason="bubblewrap not installed")
def test_bwrap_hides_the_server(monkeypatch):
    monkeypatch.setenv("CHALKLINE_PYTHON_SANDBOX", "bwrap")
    probe = (
        "import os, socket\n"
        f"print(os.path.exists({str(GRADING_DIR)!r}))\n"
        "print(os.path.exists('/etc/passwd'), os.path.exists('/home'))\n"
        "try:\n    socket.create_connection(('1.1.1.1', 53), timeout=1); print('net')\n"
        "except OSError:\n    print('no net')\n"
    )
    result = run_python(probe, "")
    assert result.stdout == "False\nFalse False\nno net\n", result


def test_without_a_sandbox_grading_is_unavailable(index, keys, monkeypatch):
    monkeypatch.setenv("CHALKLINE_PYTHON_SANDBOX", "bwrap")
    monkeypatch.setattr(python_runner.shutil, "which", lambda name: None)
    python_runner.bwrap.cache_clear()
    try:
        result = grade_program(
            index, keys, "python-basic-variables", "python-basic-variables-ex-01", "print(1)"
        )
    finally:
        python_runner.bwrap.cache_clear()
    assert result["status"] == "unavailable"


def test_quiz_feedback_in_both_languages(index, keys):
    quiz = quiz_keys(index, keys)
    lesson, question = "python-basic-variables", "python-basic-variables-quiz-01"
    right = grade_quiz(index, quiz, lesson, question, ["b"], lang="en")
    assert right == {"status": "correct", "message": "`b` still refers to 10."}
    wrong = grade_quiz(index, quiz, lesson, question, ["c"], lang="vi")
    assert wrong["status"] == "incorrect" and "chỉ đổi `a`" in wrong["message"]


def post(path, body):
    async def call():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(
            transport=transport,
            base_url="http://test",
            cookies={auth.COOKIE: auth.open_session("admin")},
        ) as client:
            return await client.post(path, json=body)

    return asyncio.run(call())


def test_grade_and_quiz_endpoints():
    lesson = "python-basic-variables"
    response = post(
        "/api/python/grade",
        {
            "lesson_id": lesson,
            "exercise_id": f"{lesson}-ex-01",
            "code": "a = int(input())\nb = int(input())\nprint(a)\nprint(a + b)\n",
            "lang": "en",
        },
    )
    assert response.status_code == 200
    assert response.json()["status"] == "correct"
    assert response.headers["cache-control"] == "no-store"
    quiz = post(
        "/api/content/quiz/grade",
        {"lesson_id": lesson, "quiz_id": f"{lesson}-quiz-01", "option_ids": ["b"]},
    )
    assert quiz.status_code == 200 and quiz.json()["status"] == "correct"
    missing = post(
        "/api/python/grade",
        {"lesson_id": "python-nope", "exercise_id": "python-nope-ex-01", "code": "print(1)"},
    )
    assert missing.status_code == 404
    bad = post("/api/python/grade", {"lesson_id": lesson, "code": "x"})
    assert bad.status_code == 422


def test_a_traceback_names_main_py():
    error = run_python("x = 1\nprint(1 / 0)\n", "").stderr
    assert 'File "main.py", line 2' in error and "chalkline-py" not in error
