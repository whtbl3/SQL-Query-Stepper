"""Every query in every lesson file runs on the sample tables (spec 040).

Lessons never state results: they show queries the Stepper runs. So a lesson is right when
each of its queries steps through, and each practice reference checks as its own answer.
"""

import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from sqlstepper import app as app_module
from sqlstepper.engine import Engine

from .conftest import signed_in

FRONTEND = Path(__file__).resolve().parents[2] / "frontend" / "src"
LESSONS = sorted(
    [
        *(FRONTEND / "learn" / "lessons").glob("*.json"),
        *(FRONTEND / "learn" / "reviews").glob("*.json"),
    ]
)
SAMPLES = json.loads((FRONTEND / "samples.json").read_text())


def _questions(unit: dict) -> list[dict]:
    return unit.get("quiz", {}).get("questions", [])


def _exercises(unit: dict) -> list[dict]:
    return unit.get("practice", {}).get("exercises", [])


def _queries(unit: dict) -> list[str]:
    found = [b["sql"] for b in unit.get("learn", {}).get("blocks", []) if "sql" in b]
    found += [q["sql"] for q in _questions(unit) if q.get("sql")]
    for exercise in _exercises(unit):
        found.append(exercise["reference"])
        if exercise.get("starter"):
            found.append(exercise["starter"])
    return found


@pytest.fixture
def client(monkeypatch) -> TestClient:
    monkeypatch.setattr(app_module, "engine", Engine())
    test_client = signed_in(TestClient(app_module.app))
    for table in SAMPLES["tables"]:
        loaded = test_client.post(
            "/api/tables", json={"markdown": table["markdown"], "default_name": table["name"]}
        )
        assert loaded.status_code == 200, loaded.json()
    return test_client


def test_there_are_lessons():
    assert LESSONS


@pytest.mark.parametrize("path", LESSONS, ids=lambda p: p.stem)
def test_lesson_file_shape(path: Path):
    unit = json.loads(path.read_text())
    assert unit["unit"] == path.stem
    assert set(unit) <= {"unit", "draft", "learn", "quiz", "practice"}
    for question in _questions(unit):
        assert sum(1 for o in question["options"] if o.get("correct")) == 1
        assert all(o["why"] for o in question["options"])
    names = {t["name"] for t in SAMPLES["tables"]}
    for exercise in _exercises(unit):
        assert exercise["title"] and exercise["task"]
        assert set(exercise["tables"]) <= names


@pytest.mark.parametrize("path", LESSONS, ids=lambda p: p.stem)
def test_every_lesson_query_steps_through(client, path: Path):
    for sql in _queries(json.loads(path.read_text())):
        result = client.post("/api/steps", json={"sql": sql})
        assert result.status_code == 200, (sql, result.json())


@pytest.mark.parametrize("path", LESSONS, ids=lambda p: p.stem)
def test_every_reference_is_its_own_answer(client, path: Path):
    for exercise in _exercises(json.loads(path.read_text())):
        reference = exercise["reference"]
        body = {"sql": reference, "reference": reference, "ordered": exercise.get("ordered", False)}
        assert client.post("/api/check", json=body).json()["correct"] is True
        if exercise.get("starter"):
            starter = {"sql": exercise["starter"], "reference": reference}
            # A starter is where the learner begins, never the answer itself.
            assert client.post("/api/check", json=starter).json()["correct"] is False
