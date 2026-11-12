"""The four exercise types graded on the server: single choice, multiple select, matching
(quiz questions or choice exercises) and SQL coding (tests/test_exercise_grading.py)."""

import pytest
from pydantic import ValidationError

from sqlstepper.content_contract import Exercises, Quizzes
from sqlstepper.quiz_grading import GradingError, PrivateKeys, grade_quiz, validate_keys

OPTIONS = [{"id": i, "text": f"Option {i}"} for i in ("a", "b", "c", "d")]
LEFT = [{"id": "l-select", "text": "SELECT"}, {"id": "l-where", "text": "WHERE"}]
RIGHT = [
    {"id": "r-rows", "text": "lọc dòng"},
    {"id": "r-cols", "text": "chọn cột"},
    {"id": "r-sort", "text": "sắp xếp"},
]
FEEDBACK = {"mode": "server", "pending_message": "Đang chấm."}


def lesson(status: str = "published") -> dict:
    quizzes = Quizzes.model_validate(
        {
            "schema_version": 1,
            "quizzes": [
                {
                    "id": "q-single",
                    "type": "multiple_choice",
                    "prompt": "Một?",
                    "options": OPTIONS,
                    "feedback": FEEDBACK,
                },
                {
                    "id": "q-multi",
                    "type": "multiple_select",
                    "prompt": "Nhiều?",
                    "options": OPTIONS,
                    "hints": ["Có hai đáp án."],
                    "feedback": FEEDBACK,
                },
                {
                    "id": "q-match",
                    "type": "matching",
                    "prompt": "Ghép?",
                    "left": LEFT,
                    "right": RIGHT,
                    "feedback": FEEDBACK,
                },
            ],
        }
    ).model_dump()["quizzes"]
    exercises = Exercises.model_validate(
        {
            "schema_version": 1,
            "exercises": [
                {
                    "id": "ex-match",
                    "type": "matching",
                    "title": "Ghép mệnh đề",
                    "prompt": "Ghép?",
                    "difficulty": "easy",
                    "left": LEFT,
                    "right": RIGHT,
                    "hints": ["WHERE đứng sau FROM."],
                },
                {
                    "id": "ex-multi",
                    "type": "multiple_select",
                    "title": "Chọn",
                    "prompt": "Nhiều?",
                    "difficulty": "easy",
                    "options": OPTIONS,
                    "hints": [],
                },
            ],
        }
    ).model_dump()["exercises"]
    return {"id": "sql-test", "status": status, "quizzes": quizzes, "exercises": exercises}


def keys(**override) -> PrivateKeys:
    answers = {
        "q-single": {"correct_option_id": "b", "explanation": "B là đúng."},
        "q-multi": {"correct_option_ids": ["a", "c"], "explanation": "A và C."},
        "q-match": {
            "correct_matches": {"l-select": "r-cols", "l-where": "r-rows"},
            "explanation": "SELECT chọn cột, WHERE lọc dòng.",
        },
        "ex-match": {
            "correct_matches": {"l-select": "r-cols", "l-where": "r-rows"},
            "explanation": "Đúng thứ tự vai trò.",
        },
        "ex-multi": {"correct_option_ids": ["d"], "explanation": "Chỉ D."},
    }
    answers.update(override)
    return PrivateKeys.model_validate(
        {"schema_version": 1, "purpose": "test", "lessons": {"sql-test": answers}}
    )


INDEX = {"lessons": [lesson()]}


def grade(activity: str, options=None, matches=None) -> dict:
    return grade_quiz(INDEX, keys(), "sql-test", activity, options, matches=matches)


def test_single_choice_keeps_its_old_answer():
    assert grade("q-single", ["b"]) == {"status": "correct", "message": "B là đúng."}
    assert grade("q-single", ["a"])["status"] == "incorrect"


def test_multiple_select_needs_every_right_option_and_no_other():
    assert grade("q-multi", ["c", "a"])["status"] == "correct"
    missing = grade("q-multi", ["a"])
    assert missing["status"] == "incorrect" and "1/2" in missing["message"]
    extra = grade("q-multi", ["a", "c", "d"])
    assert extra["status"] == "incorrect" and "1 wrong one." in extra["message"]
    # A wrong answer never carries the key's explanation (it would give the answer away).
    assert "A và C" not in missing["message"] + extra["message"]


def test_matching_counts_right_pairs_without_naming_them():
    right = grade("q-match", matches={"l-select": "r-cols", "l-where": "r-rows"})
    assert right == {"status": "correct", "message": "SELECT chọn cột, WHERE lọc dòng."}
    half = grade("q-match", matches={"l-select": "r-cols", "l-where": "r-sort"})
    assert half["status"] == "incorrect" and half["message"].startswith("1/2 pairs right")
    assert "r-rows" not in half["message"] and "lọc dòng" not in half["message"]


def test_choice_exercises_are_graded_like_quiz_questions():
    assert grade("ex-match", matches={"l-select": "r-cols", "l-where": "r-rows"})["status"] == (
        "correct"
    )
    assert grade("ex-multi", ["d"])["status"] == "correct"
    assert grade("ex-multi", ["a"])["status"] == "incorrect"


@pytest.mark.parametrize(
    ("activity", "options", "matches"),
    [
        ("q-single", ["a", "b"], None),  # one option only
        ("q-multi", [], None),  # nothing picked
        ("q-multi", ["z"], None),  # not an option
        ("q-match", None, {"l-select": "r-cols"}),  # every left item is paired
        ("q-match", None, {"l-select": "r-cols", "l-where": "nope"}),  # a right item
        ("q-match", ["a"], None),  # options are not a pairing
        ("q-single", None, {"l-select": "r-cols"}),  # a pairing is not a choice
    ],
)
def test_malformed_submissions_are_refused(activity, options, matches):
    with pytest.raises(GradingError) as error:
        grade(activity, options, matches)
    assert error.value.code == "INVALID_SELECTION"


@pytest.mark.parametrize(
    "bad",
    [
        {"q-multi": {"correct_option_id": "a", "explanation": "x"}},  # multi keyed as single
        {"q-match": {"correct_matches": {"l-select": "r-cols"}, "explanation": "x"}},
        {"q-match": {"correct_option_ids": ["a"], "explanation": "x"}},
        {"q-single": {"correct_option_id": "z", "explanation": "x"}},
    ],
)
def test_a_key_that_does_not_fit_its_activity_is_refused(bad):
    with pytest.raises(GradingError) as error:
        validate_keys(INDEX, keys(**bad), "sql-test")
    assert error.value.code == "GRADING_DATA_INVALID"


def test_every_choice_activity_needs_a_key():
    partial = keys()
    del partial.lessons["sql-test"]["ex-match"]
    with pytest.raises(GradingError):
        validate_keys(INDEX, partial, "sql-test")


def test_a_draft_is_graded_only_in_preview():
    draft = {"lessons": [lesson("draft")]}
    with pytest.raises(GradingError):
        grade_quiz(draft, keys(), "sql-test", "q-single", ["b"])
    assert grade_quiz(draft, keys(), "sql-test", "q-single", ["b"], allow_draft=True)


@pytest.mark.parametrize(
    "quiz",
    [
        {"type": "matching", "options": OPTIONS, "left": LEFT, "right": RIGHT},
        {"type": "matching", "left": LEFT[:1], "right": RIGHT},
        {"type": "matching", "left": LEFT, "right": RIGHT[:1]},
        {"type": "multiple_select", "options": OPTIONS[:1]},
        {"type": "multiple_choice", "options": OPTIONS, "left": LEFT, "right": RIGHT},
    ],
)
def test_the_contract_refuses_a_malformed_shape(quiz):
    with pytest.raises(ValidationError):
        Quizzes.model_validate(
            {
                "schema_version": 1,
                "quizzes": [{"id": "q", "prompt": "?", "feedback": FEEDBACK, **quiz}],
            }
        )
