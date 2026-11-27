"""What is Premium (spec 063): content/access.yaml, read once and kept until it changes."""

import functools
import re
from pathlib import Path

import yaml

ACCESS = Path(__file__).resolve().parents[2] / "content/access.yaml"
LEVEL = re.compile(r"^(basic|intermediate|advanced)-\d+$")


@functools.cache
def _rules(stamp: int) -> dict:
    data = yaml.safe_load(ACCESS.read_text(encoding="utf-8")) or {}
    if data.get("schema_version") != 1:
        raise ValueError("content/access.yaml: schema_version 1 expected")
    return data


def rules() -> dict:
    try:
        stamp = ACCESS.stat().st_mtime_ns
    except OSError:
        return {}
    return _rules(stamp)


def level_is_premium(course: str, level: str | None) -> bool:
    chosen = (rules().get("courses") or {}).get(course)
    if chosen == "all":
        return True
    return bool(chosen) and level in chosen


def lesson_level(lesson_id: str, level: str | None = None) -> str | None:
    """A lesson's level: given (content lessons), or read from its id (basic-07)."""
    if level:
        return level
    found = LEVEL.match(lesson_id)
    return found.group(1) if found else None


def lesson_is_premium(lesson_id: str, course: str = "sql", level: str | None = None) -> bool:
    return level_is_premium(course, lesson_level(lesson_id, level))


def modeling_is_premium(_slug: str) -> bool:
    return rules().get("modeling") == "all"


def python_interview_is_premium(_problem_id: str) -> bool:
    return rules().get("python_interviews") == "all"


def suggestions_are_premium() -> bool:
    return bool(rules().get("interview_suggestions"))


def interview_is_premium(case: dict) -> bool:
    """Hard, or Medium in a popular pattern; never a source the list excludes."""
    rule = rules().get("interviews") or {}
    if case["id"] in (rule.get("free_ids") or ()):
        return False
    if case["id"] in (rule.get("premium_ids") or ()):
        return True
    if case.get("source") in (rule.get("never_sources") or ()):
        return False
    if case.get("difficulty") == "Hard":
        return bool(rule.get("hard"))
    return case.get("difficulty") == "Medium" and case.get("topic") in (
        rule.get("medium_topics") or ()
    )


def main(argv=None):
    """`--json`: the rules for the build (content-plugin.mjs). `--check-dist DIR`: fail when the
    text of any Premium lesson or exercise is in the built site."""
    import argparse
    import json
    import sys

    parser = argparse.ArgumentParser(prog="python -m sqlstepper.access")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--check-dist", type=Path)
    args = parser.parse_args(argv)
    if args.json:
        print(json.dumps(rules(), ensure_ascii=False))
        return 0
    if args.check_dist:
        leaks = check_dist(args.check_dist)
        for leak in leaks:
            print(f"Premium text in the build: {leak}", file=sys.stderr)
        print(f"Premium check: {len(samples())} samples, {len(leaks)} found in {args.check_dist}")
        return 1 if leaks else 0
    parser.print_help()
    return 2


APP = ACCESS.parents[1]
LEGACY = APP / "frontend/src/learn/lessons"
MODELING = APP / "frontend/src/learn/modeling"


def _texts(node, found):
    """Every text run of a lesson or exercise, long enough to recognise."""
    if isinstance(node, dict):
        for key, value in node.items():
            if key in ("text", "raw", "instructions", "prompt", "brief", "body") and isinstance(
                value, str
            ):
                found.append(value)
            else:
                _texts(value, found)
    elif isinstance(node, list):
        for item in node:
            _texts(item, found)


def _sample(node, shared: set[str] = frozenset()) -> str | None:
    """A sentence of a Premium item that no Free item has: if the build holds it, it leaked."""
    found: list[str] = []
    _texts(node, found)
    long = [
        text.strip() for text in found if len(text.strip()) >= 40 and text.strip() not in shared
    ]
    return long[len(long) // 2][:60] if long else None


def _free_texts() -> set[str]:
    import json

    from sqlstepper.pg_api import published_content

    found: list[str] = []
    for lesson in published_content().get("lessons", []):
        if not lesson_is_premium(lesson["id"], "sql", lesson.get("level_id")):
            _texts({"blocks": lesson.get("blocks"), "x": lesson.get("exercises")}, found)
    for path in LEGACY.glob("*.json"):
        if not lesson_is_premium(path.stem):
            _texts(json.loads(path.read_text(encoding="utf-8")), found)
    return {text.strip() for text in found}


def samples() -> dict[str, str]:
    """A sentence from the middle of each Premium lesson and exercise: if it is in the build,
    the build gives Premium away."""
    import json

    from sqlstepper.pg_api import published_content
    from sqlstepper.python_grading import published_python

    found = {}
    shared = _free_texts()
    for course, index in (("sql", published_content()), ("python", published_python())):
        for lesson in index.get("lessons", []):
            if lesson_is_premium(lesson["id"], course, lesson.get("level_id")):
                text = _sample(
                    {"blocks": lesson.get("blocks"), "x": lesson.get("exercises")}, shared
                )
                if text:
                    found[lesson["id"]] = text
    for path in sorted(LEGACY.glob("*.json")):
        if lesson_is_premium(path.stem):
            text = _sample(json.loads(path.read_text(encoding="utf-8")), shared)
            if text:
                found[f"legacy {path.stem}"] = text
    for path in sorted(MODELING.glob("*.json")):
        if modeling_is_premium(path.stem):
            text = _sample(json.loads(path.read_text(encoding="utf-8")), shared)
            if text:
                found[f"modeling {path.stem}"] = text
    return found


def check_dist(dist: Path) -> list[str]:
    import json

    built = "\n".join(
        path.read_text(encoding="utf-8", errors="ignore")
        for path in dist.rglob("*")
        if path.is_file() and path.suffix in (".js", ".json", ".html", ".mjs")
    )
    leaks = []
    for name, text in samples().items():
        # Text in a bundle is JSON-escaped; look for both spellings.
        escaped = json.dumps(text, ensure_ascii=False)[1:-1]
        if text in built or escaped in built:
            leaks.append(f"{name}: {text!r}")
    return leaks


if __name__ == "__main__":
    raise SystemExit(main())
