"""Spec 063: what content/access.yaml makes Premium."""

from sqlstepper import access


def test_course_levels():
    assert not access.lesson_is_premium("basic-07")
    assert access.lesson_is_premium("intermediate-03")
    assert access.lesson_is_premium("advanced-50")
    assert not access.lesson_is_premium("sql-basic-database-la-gi", level="basic")
    assert access.lesson_is_premium("sql-join", level="intermediate")
    assert access.lesson_is_premium("python-intro", course="python", level="basic")
    assert not access.lesson_is_premium("anything", course="r")


def test_modeling_python_interviews_and_suggestions():
    assert access.modeling_is_premium("ecommerce-star")
    assert access.python_interview_is_premium("two-sum")
    assert access.suggestions_are_premium()


def test_the_interview_rule():
    case = {"id": "x", "difficulty": "Hard", "topic": "Joins"}
    assert access.interview_is_premium(case)
    assert access.interview_is_premium({**case, "difficulty": "Medium", "topic": "Funnel"})
    assert not access.interview_is_premium({**case, "difficulty": "Medium", "topic": "Joins"})
    assert not access.interview_is_premium({**case, "difficulty": "Easy", "topic": "Funnel"})
    assert not access.interview_is_premium({**case, "source": "datalemur"})


def test_the_rule_over_the_whole_library():
    from sqlstepper.interview_api import catalog

    cases = catalog()["cases"]
    locked = [case for case in cases if access.interview_is_premium(case)]
    assert all(case.get("source") != "datalemur" for case in locked)
    # The committed catalogue alone (tests run without the local problem files).
    assert {case["id"] for case in locked} == {
        case["id"]
        for case in cases
        if case["difficulty"] == "Hard"
        or (
            case["difficulty"] == "Medium"
            and case["topic"] in access.rules()["interviews"]["medium_topics"]
        )
    }
