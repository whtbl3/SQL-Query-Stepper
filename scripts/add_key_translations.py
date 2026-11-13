"""Adds English explanations to the private quiz keys (spec 060).

    uv run --project backend python scripts/add_key_translations.py scripts/translations/<file>.json

The JSON maps lesson ID -> activity ID -> {"explanation": ..., "wrong_option_reasons": {...}}.
Each entry is written beside the Vietnamese as explanation_en / wrong_option_reasons_en, in
whichever key file holds that lesson. Re-running replaces the English; nothing else changes.
"""

import json
import sys
from pathlib import Path

KEYS = Path(__file__).resolve().parents[1] / "private" / "grading" / "sql"


def main(source: str) -> None:
    english = json.loads(Path(source).read_text(encoding="utf-8"))
    # The quiz key files: chapter-01.json and lessons-*.json (quiz_grading.key_files).
    paths = [KEYS / "chapter-01.json", *sorted(KEYS.glob("lessons-*.json"))]
    files = {path: json.loads(path.read_text(encoding="utf-8")) for path in paths}
    for lesson_id, answers in english.items():
        holder = next((p for p, d in files.items() if lesson_id in d["lessons"]), None)
        if holder is None:
            raise SystemExit(f"No key file holds {lesson_id}")
        keys = files[holder]["lessons"][lesson_id]
        for activity_id, words in answers.items():
            if activity_id not in keys:
                raise SystemExit(f"{lesson_id}: no key for {activity_id}")
            key = keys[activity_id]
            key["explanation_en"] = words["explanation"]
            reasons = words.get("wrong_option_reasons", {})
            if set(reasons) != set(key.get("wrong_option_reasons", {})):
                raise SystemExit(f"{lesson_id}/{activity_id}: wrong-option reasons differ")
            if reasons:
                key["wrong_option_reasons_en"] = reasons
        missing = set(keys) - set(answers)
        if missing:
            raise SystemExit(f"{lesson_id}: no English for {sorted(missing)}")
    for path, data in files.items():
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"English added for {len(english)} lessons.")


if __name__ == "__main__":
    main(sys.argv[1])
