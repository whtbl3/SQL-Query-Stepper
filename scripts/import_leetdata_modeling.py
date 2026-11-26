"""Build the Data Modeling practice content from the LeetData crawl and its Vietnamese
strings (spec 052).

In:  .local/imports/leetdata-modeling/{index.json, en/<slug>.json, vi/<slug>.json}
Out: frontend/src/learn/modeling/<slug>.json   one exercise, loaded when opened
     frontend/src/learn/practice-data.json     its "modeling" list (the library cards)

Run: python3 scripts/import_leetdata_modeling.py   (after check_leetdata_vi.py passes),
     then `make format` so Biome lays out the JSON it writes.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from check_leetdata_vi import problems_of  # noqa: E402

APP = Path(__file__).resolve().parent.parent
SRC = APP / ".local" / "imports" / "leetdata-modeling"
OUT = APP / "frontend" / "src" / "learn" / "modeling"
PRACTICE = APP / "frontend" / "src" / "learn" / "practice-data.json"

# Library order and the short topic names the cards already use.
TOPICS = {
    "dimensional-modeling": "Dimensional",
    "normalization": "Normalization",
    "denormalization": "Denormalization",
    "multi-entity-relationships": "Relationships",
    "event-modeling": "Event",
    "temporal-scd": "Temporal",
    "schema-evolution": "Schema Evolution",
    "data-vault": "Data Vault",
}
LEVELS = {"easy": "Easy", "medium": "Medium", "hard": "Hard"}


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def exercise_of(en: dict, vi: dict, kept: dict | None) -> dict:
    rules = en["validationRules"]
    t = vi.get
    return {
        "slug": en["slug"],
        "title": t("title"),
        "level": LEVELS[en["difficulty"]],
        "topic": TOPICS[en["category"]],
        "domain": en["domain"],
        "summary": kept["summary"] if kept else t("summary"),
        "points": kept["points"] if kept else [],
        "scenario": t("scenario"),
        "questions": [
            {"id": q["id"], "text": t(f"bq.{i}"), "concepts": q.get("requiredConcepts", [])}
            for i, q in enumerate(en.get("businessQuestions", []))
        ],
        "constraints": [t(f"constraint.{i}") for i in range(len(en.get("constraints", [])))],
        "hints": [t(f"hint.{i}") for i in range(len(en.get("hints", [])))],
        "alternatives": [
            {
                "name": t(f"alt.{i}.name"),
                "description": t(f"alt.{i}.description"),
                "tradeoff": t(f"alt.{i}.tradeoff"),
                "valid": a.get("valid", True),
            }
            for i, a in enumerate(en.get("alternativeApproaches", []))
        ],
        "editorial": t("editorial"),
        "rules": {
            "entities": [
                {
                    "role": e["role"],
                    "description": t(f"ent.{i}"),
                    "nameHints": e.get("nameHints", []),
                    "columns": [
                        *e.get("mustHaveColumns", {}).get("measures", []),
                        *e.get("mustHaveColumns", {}).get("attributes", []),
                    ],
                    "minForeignKeys": e.get("mustHaveColumns", {})
                    .get("foreignKeys", {})
                    .get("min", 0),
                }
                for i, e in enumerate(rules.get("requiredEntities", []))
            ],
            "relationships": [
                {
                    "from": r["from"],
                    "to": r["to"],
                    "cardinality": r.get("cardinality", ""),
                    "description": t(f"rel.{i}"),
                }
                for i, r in enumerate(rules.get("requiredRelationships", []))
            ],
            "antiPatterns": [
                {"id": a["id"], "text": t(f"anti.{i}"), "severity": a.get("severity", "error")}
                for i, a in enumerate(rules.get("antiPatterns", []))
            ],
            "bonus": [
                {"id": b["id"], "text": t(f"bonus.{i}"), "points": b.get("points", 0)}
                for i, b in enumerate(rules.get("bonusCriteria", []))
            ],
        },
        "reference": en["referenceSchema"],
        # The brief as LeetData wrote it, for the EN/VI switch on the page.
        "en": {
            "title": en["title"],
            "scenario": en["scenario"],
            "questions": [q["question"] for q in en.get("businessQuestions", [])],
            "constraints": list(en.get("constraints", [])),
            "hints": list(en.get("hints", [])),
            "editorial": en.get("editorial", ""),
            "alternatives": [
                {k: a.get(k, "") for k in ("name", "description", "tradeoff")}
                for a in en.get("alternativeApproaches", [])
            ],
            # The rules' own words, for the check's report in English.
            "entities": [e.get("description", "") for e in rules.get("requiredEntities", [])],
            "relationships": [
                r.get("description", "") for r in rules.get("requiredRelationships", [])
            ],
            "antiPatterns": [
                a.get("check") or a.get("description", "") for a in rules.get("antiPatterns", [])
            ],
            "bonus": [b.get("description", "") for b in rules.get("bonusCriteria", [])],
        },
    }


def main() -> int:
    index = load(SRC / "index.json")
    bad = {item["slug"]: problems_of(item["slug"]) for item in index}
    bad = {slug: errors for slug, errors in bad.items() if errors}
    if bad:
        print(f"Translations not ready: {sorted(bad)} (run check_leetdata_vi.py)")
        return 1

    practice = load(PRACTICE)
    # The 15 earlier cards keep their Vietnamese summary and points (spec 052). Once
    # imported, cards carry their slug; before, they are matched by their English title,
    # which the crawl's titles start with.
    earlier = {e["title"].lower(): e for e in practice["modeling"] if not e.get("slug")}
    by_slug = {e["slug"]: e for e in practice["modeling"] if e.get("slug") and e.get("points")}
    expected = len(earlier) or len(by_slug)

    def kept_for(slug: str, title: str) -> dict | None:
        if slug in by_slug:
            return by_slug[slug]
        lower = title.lower()
        return next((e for t, e in earlier.items() if lower == t or lower.startswith(t)), None)

    order = list(TOPICS)
    index.sort(key=lambda it: (order.index(it["category"]), list(LEVELS).index(it["difficulty"])))

    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.json"):
        old.unlink()
    english_summaries = {
        e["slug"]: e["summary_en"]
        for e in practice["modeling"]
        if e.get("slug") and e.get("summary_en")
    }
    cards, matched = [], 0
    for item in index:
        en = load(SRC / "en" / f"{item['slug']}.json")
        vi = load(SRC / "vi" / f"{item['slug']}.json")
        kept = kept_for(en["slug"], en["title"])
        matched += kept is not None
        ex = exercise_of(en, vi, kept)
        (OUT / f"{ex['slug']}.json").write_text(
            json.dumps(ex, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
        )
        others = [tag for tag in en.get("topics", []) if tag != en["category"]]
        cards.append(
            {
                "slug": ex["slug"],
                "title": ex["title"],
                # English for the library (spec 060): the crawl's title; its summary was
                # written by hand and is kept from the previous library.
                "title_en": en["title"],
                "level": ex["level"],
                "topic": ex["topic"],
                "tags": [*others, en["domain"]],
                "summary": ex["summary"],
                "summary_en": english_summaries.get(ex["slug"], ex["summary"]),
                "points": ex["points"],
            }
        )

    if matched != expected:
        print(f"Only {matched} of the {expected} earlier cards were matched")
        return 1
    practice["modeling"] = cards
    PRACTICE.write_text(json.dumps(practice, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{len(cards)} exercises -> {OUT.relative_to(APP)}; {matched} kept their earlier summary")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
