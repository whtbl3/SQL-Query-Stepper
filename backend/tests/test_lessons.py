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

FRONTEND = Path(__file__).resolve().parents[2] / "frontend" / "src"
LESSONS = sorted((FRONTEND / "learn" / "topics").glob("*.json"))
SAMPLES = json.loads((FRONTEND / "samples.json").read_text())


def _queries(lesson: dict) -> list[str]:
    found = []
    for part in lesson["parts"]:
        if part["kind"] == "theory":
            found += [b["sql"] for b in part["blocks"] if "sql" in b]
        elif part["kind"] == "quiz" and part.get("sql"):
            found.append(part["sql"])
        elif part["kind"] == "practice":
            found.append(part["reference"])
            if part.get("starter"):
                found.append(part["starter"])
    return found


@pytest.fixture
def client(monkeypatch) -> TestClient:
    monkeypatch.setattr(app_module, "engine", Engine())
    test_client = TestClient(app_module.app)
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
    lesson = json.loads(path.read_text())
    assert lesson["topic"] == path.stem
    assert lesson["parts"]
    for part in lesson["parts"]:
        assert part["kind"] in {"theory", "quiz", "practice"}
        assert part["title"]
        if part["kind"] == "quiz":
            assert sum(1 for o in part["options"] if o.get("correct")) == 1
            assert all(o["why"] for o in part["options"])
        if part["kind"] == "practice":
            names = {t["name"] for t in SAMPLES["tables"]}
            assert set(part["tables"]) <= names


@pytest.mark.parametrize("path", LESSONS, ids=lambda p: p.stem)
def test_every_lesson_query_steps_through(client, path: Path):
    for sql in _queries(json.loads(path.read_text())):
        result = client.post("/api/steps", json={"sql": sql})
        assert result.status_code == 200, (sql, result.json())


@pytest.mark.parametrize("path", LESSONS, ids=lambda p: p.stem)
def test_every_reference_is_its_own_answer(client, path: Path):
    for part in json.loads(path.read_text())["parts"]:
        if part["kind"] != "practice":
            continue
        body = {"sql": part["reference"], "reference": part["reference"]}
        result = client.post("/api/check", json={**body, "ordered": part.get("ordered", False)})
        assert result.json()["correct"] is True
        if part.get("starter"):
            starter = {"sql": part["starter"], "reference": part["reference"]}
            # A starter is where the learner begins, never the answer itself.
            assert client.post("/api/check", json=starter).json()["correct"] is False
