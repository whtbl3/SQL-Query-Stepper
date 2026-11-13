"""Server-only grading for Content System choice activities: a lesson's quiz questions and
its choice exercises (single choice, multiple select, matching). No answer is serialized to
the browser before a submission, and a wrong submission is never answered with the key."""

import json
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from sqlstepper.content_system import ROOT, unique_json

GRADING_DIR = ROOT / "private" / "grading" / "sql"
ANSWER_KEYS = GRADING_DIR / "chapter-01.json"
# Quiz key files read by the server; each lists lessons by stable ID. Never public. A new
# package adds its own `lessons-<from>-<to>.json` beside these, with no change to the code.
LEGACY_KEY_FILES = (ANSWER_KEYS, GRADING_DIR / "lessons-03-11.json")


def key_files(directory: Path = GRADING_DIR) -> tuple[Path, ...]:
    found = sorted(directory.glob("lessons-*.json"))
    return tuple(dict.fromkeys([ANSWER_KEYS, *found]))


KEY_FILES = key_files()

# The types answered with exactly one option.
SINGLE = {"multiple_choice", "true_false", "predict_sql_output", "find_sql_error"}


class GradingError(ValueError):
    def __init__(self, code: str, message: str, status: int = 422):
        self.code = code
        self.message = message
        self.status = status
        super().__init__(message)


class PrivateAnswer(BaseModel):
    """One activity's key. Exactly one of the three answers, matching its type."""

    model_config = ConfigDict(extra="forbid", strict=True)
    # Single choice (multiple_choice, true_false, predict_sql_output, find_sql_error).
    correct_option_id: str | None = Field(default=None, min_length=1)
    # multiple_select: every option that is right, no other.
    correct_option_ids: list[str] | None = Field(default=None, min_length=1)
    # matching: each left item's right item.
    correct_matches: dict[str, str] | None = None
    explanation: str = Field(min_length=1)
    # Single choice only, optional: why each wrong option is wrong.
    wrong_option_reasons: dict[str, str] = Field(default_factory=dict)
    # English (spec 060): the same words for a lesson read in English.
    explanation_en: str | None = Field(default=None, min_length=1)
    wrong_option_reasons_en: dict[str, str] = Field(default_factory=dict)


class PrivateKeys(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    schema_version: Literal[1]
    purpose: str
    grading_required: str = ""
    dataset_id: str | None = None
    dataset_revision: int | None = None
    lessons: dict[str, dict[str, PrivateAnswer]]


def load_keys(path: Path | None = None) -> PrivateKeys:
    """One key file, or (default) every key file merged; a lesson may appear once."""
    paths = (path,) if path else key_files()
    merged: PrivateKeys | None = None
    try:
        for item in paths:
            raw = json.loads(item.read_text(encoding="utf-8"), object_pairs_hook=unique_json)
            keys = PrivateKeys.model_validate(raw)
            if merged is None:
                merged = keys
                continue
            if set(merged.lessons) & set(keys.lessons):
                raise ValueError("duplicate lesson key")
            merged.lessons.update(keys.lessons)
        assert merged is not None
        return merged
    except (OSError, ValueError, ValidationError) as error:
        raise GradingError(
            "GRADING_DATA_INVALID", "The quiz grading data is not valid.", 503
        ) from error


def choice_activities(lesson: dict) -> list[dict]:
    """What a key file grades for a lesson: its quiz questions, then its choice exercises."""
    return lesson["quizzes"] + [
        exercise
        for exercise in lesson["exercises"]
        if exercise["type"] in {"multiple_choice", "multiple_select", "matching"}
    ]


def key_fits(activity: dict, answer: PrivateAnswer, english: bool = False) -> bool:
    kind = activity["type"]
    # English (spec 060): a lesson read in English has every explanation in English too,
    # and the wrong-option reasons for the same options.
    if english and answer.explanation_en is None:
        return False
    if answer.wrong_option_reasons_en and set(answer.wrong_option_reasons_en) != set(
        answer.wrong_option_reasons
    ):
        return False
    if english and answer.wrong_option_reasons and not answer.wrong_option_reasons_en:
        return False
    given = [
        answer.correct_option_id is not None,
        answer.correct_option_ids is not None,
        answer.correct_matches is not None,
    ]
    if sum(given) != 1:
        return False
    if kind == "matching":
        left = {item["id"] for item in activity["left"]}
        right = {item["id"] for item in activity["right"]}
        matches = answer.correct_matches
        return (
            matches is not None
            and set(matches) == left
            and set(matches.values()) <= right
            and not answer.wrong_option_reasons
        )
    allowed = {option["id"] for option in activity["options"]}
    if kind == "multiple_select":
        ids = answer.correct_option_ids
        return (
            ids is not None
            and len(ids) == len(set(ids))
            and set(ids) <= allowed
            and not answer.wrong_option_reasons
        )
    return (
        answer.correct_option_id in allowed
        and (
            not answer.wrong_option_reasons
            or set(answer.wrong_option_reasons) == allowed - {answer.correct_option_id}
        )
        and all(reason.strip() for reason in answer.wrong_option_reasons.values())
    )


def validate_keys(index: dict, keys: PrivateKeys, lesson_id: str | None = None) -> None:
    lessons = {item["id"]: item for item in index["lessons"]}
    targets = {lesson_id: keys.lessons.get(lesson_id)} if lesson_id else keys.lessons
    for target_id, answers in targets.items():
        lesson = lessons.get(target_id)
        if not lesson or not answers:
            raise GradingError("GRADING_DATA_INVALID", "The quiz grading data is not valid.", 503)
        activities = choice_activities(lesson)
        if set(answers) != {activity["id"] for activity in activities}:
            raise GradingError("GRADING_DATA_INVALID", "The quiz grading data is not valid.", 503)
        for activity in activities:
            if not key_fits(activity, answers[activity["id"]], english="en" in lesson):
                raise GradingError(
                    "GRADING_DATA_INVALID", "The quiz grading data is not valid.", 503
                )


def grade_quiz(
    index: dict,
    keys: PrivateKeys,
    lesson_id: str,
    quiz_id: str,
    option_ids: list[str] | None = None,
    allow_draft: bool = False,
    matches: dict[str, str] | None = None,
    lang: str = "vi",
) -> dict[str, str]:
    """Grade one choice activity of a lesson (a quiz question or a choice exercise). With
    lang "en", the explanation is the English one where the key has it (spec 060)."""
    lesson = next((item for item in index["lessons"] if item["id"] == lesson_id), None)
    if not lesson or (lesson["status"] != "published" and not allow_draft):
        raise GradingError("LESSON_NOT_FOUND", "Lesson not found.", 404)
    activity = next((item for item in choice_activities(lesson) if item["id"] == quiz_id), None)
    if not activity:
        raise GradingError("QUIZ_NOT_FOUND", "Question not found in this lesson.", 404)
    kind = activity["type"]
    option_ids = option_ids or []
    if kind == "matching":
        left = {item["id"] for item in activity["left"]}
        right = {item["id"] for item in activity["right"]}
        if option_ids or not matches or set(matches) != left or not set(matches.values()) <= right:
            raise GradingError("INVALID_SELECTION", "The matching is not valid.")
    else:
        allowed = {option["id"] for option in activity["options"]}
        if (
            matches
            or not option_ids
            or len(option_ids) != len(set(option_ids))
            or not set(option_ids) <= allowed
            or (kind != "multiple_select" and len(option_ids) != 1)
        ):
            raise GradingError("INVALID_SELECTION", "The chosen answer is not valid.")
    validate_keys(index, keys, lesson_id)
    answer = keys.lessons[lesson_id][quiz_id]
    english = lang == "en" and answer.explanation_en is not None
    explanation = answer.explanation_en if english else answer.explanation
    reasons = answer.wrong_option_reasons_en if english else answer.wrong_option_reasons
    if kind == "matching":
        assert matches is not None and answer.correct_matches is not None
        right_pairs = sum(matches[item] == answer.correct_matches[item] for item in matches)
        if right_pairs == len(answer.correct_matches):
            return {"status": "correct", "message": explanation}
        return {
            "status": "incorrect",
            "message": f"{right_pairs}/{len(answer.correct_matches)} pairs right. "
            "Look at the pairs that do not match, then try again.",
        }
    if kind == "multiple_select":
        assert answer.correct_option_ids is not None
        chosen, key = set(option_ids), set(answer.correct_option_ids)
        if chosen == key:
            return {"status": "correct", "message": explanation}
        hit, extra = len(chosen & key), len(chosen - key)
        message = f"You picked {hit}/{len(key)} correct answers"
        message += f" and {extra} wrong {'one' if extra == 1 else 'ones'}." if extra else "."
        return {"status": "incorrect", "message": f"{message} Try again."}
    # Single choice: as it always was (the reason for the picked option, then the why).
    correct = option_ids == [answer.correct_option_id]
    message = explanation if correct else f"{reasons.get(option_ids[0], '')} {explanation}".strip()
    return {"status": "correct" if correct else "incorrect", "message": message}
