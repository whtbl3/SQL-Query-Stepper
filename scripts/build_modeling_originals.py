"""Build Chalkline's own data modeling exercises (2026-11-27).

    python3 scripts/build_modeling_originals.py

Reads  scripts/modeling_originals_source.py   (each exercise in Vietnamese and English)
Writes frontend/src/learn/modeling/<slug>.json  (one exercise, the shape grade.ts reads)
       frontend/src/learn/practice-data.json    (its library card, added or replaced)

After it: `cd frontend && npx vite-node scripts/modeling-fair.ts` (each exercise's `fair`,
spec 065), then Biome format.

The check that each reference schema passes its own rules is the vitest suite
(frontend/src/learn/modeling/grade.test.ts); this script checks the shape: every rule's
table exists in the reference, every concept names a real column, every foreign key lands.
"""

import importlib.util
import json
import sys
from pathlib import Path

APP = Path(__file__).resolve().parents[1]
OUT = APP / "frontend/src/learn/modeling"
PRACTICE = APP / "frontend/src/learn/practice-data.json"
STANDARD = [
    ("missing_primary_keys", "Mọi bảng phải có cột khóa chính", "Every table must have a primary key column", "error"),
    ("orphan_tables", "Không bảng nào được tách rời khỏi tất cả các bảng khác", "No table may be disconnected from all other tables", "error"),
]


def load():
    spec = importlib.util.spec_from_file_location(
        "modeling_originals_source", APP / "scripts/modeling_originals_source.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.EXERCISES


def table(spec):
    name, *columns = spec
    out = []
    for text in columns:
        parts = text.split()
        column = {"name": parts[0], "type": parts[1]}
        if "pk" in parts[2:]:
            column["isPrimaryKey"] = True
        if ">" in parts:
            column["isForeignKey"] = True
            column["references"] = parts[parts.index(">") + 1]
        out.append(column)
    return {"name": name, "columns": out}


def scenario(title, intro, requirements, questions, lang):
    heads = {
        "vi": ("Yêu cầu", "Câu hỏi nghiệp vụ schema phải trả lời được"),
        "en": ("Requirements", "Business Questions This Schema Must Support"),
    }[lang]
    i = 0 if lang == "vi" else 1
    return (
        f"## {title}\n\n{intro}\n\n### {heads[0]}\n\n"
        + "\n".join(f"- {r[i]}" for r in requirements)
        + f"\n\n### {heads[1]}\n\n"
        + "\n".join(f"{n}. {q[1 + i]}" for n, q in enumerate(questions, start=1))
    )


def build(m):
    problems = []
    tables = [table(t) for t in m["tables"]]
    columns = {t["name"]: {c["name"] for c in t["columns"]} for t in tables}
    for t in tables:
        for c in t["columns"]:
            if c.get("references"):
                target, _, col = c["references"].partition(".")
                if col not in columns.get(target, set()):
                    problems.append(f"{t['name']}.{c['name']} -> {c['references']} lands nowhere")
    for q in m["questions"]:
        for concept in q[3]:
            target, _, col = concept.partition(".")
            if col not in columns.get(target, set()):
                problems.append(f"question {q[0]}: {concept} is not a reference column")
    for e in m["entities"]:
        if e[0] not in columns:
            problems.append(f"entity {e[0]} is not a reference table")
        else:
            missing = [c for c in e[4] if not any(x in columns[e[0]] for x in c.split("|"))]
            if missing:
                problems.append(f"entity {e[0]} lacks {missing}")
    for r in m["relationships"]:
        if r[0] not in columns or r[1] not in columns:
            problems.append(f"relationship {r[0]} -> {r[1]} names a missing table")
    anti = STANDARD + list(m["anti"])
    exercise = {
        "slug": m["slug"],
        "title": m["title"][0],
        "level": m["level"],
        "topic": m["topic"],
        "domain": m["domain"],
        "summary": m["summary"][0],
        "points": list(m["points"]),
        "scenario": scenario(m["title"][0], m["intro"][0], m["requirements"], m["questions"], "vi"),
        "questions": [{"id": q[0], "text": q[1], "concepts": list(q[3])} for q in m["questions"]],
        "constraints": [c[0] for c in m["constraints"]],
        "hints": [h[0] for h in m["hints"]],
        "alternatives": [
            {"name": a[0], "description": a[2], "tradeoff": a[4], "valid": a[6]}
            for a in m["alternatives"]
        ],
        "editorial": "## Lời giải\n\n" + m["editorial"][0].strip(),
        "rules": {
            "entities": [
                {
                    "role": e[0],
                    "description": e[1],
                    "nameHints": list(e[3]),
                    "columns": list(e[4]),
                    "minForeignKeys": e[5],
                }
                for e in m["entities"]
            ],
            "relationships": [
                {"from": r[0], "to": r[1], "cardinality": r[2], "description": r[3]}
                for r in m["relationships"]
            ],
            "antiPatterns": [{"id": a[0], "text": a[1], "severity": a[3]} for a in anti],
            "bonus": [{"id": b[0], "text": b[1], "points": b[3]} for b in m["bonus"]],
        },
        "reference": {
            "tables": tables,
            "relationships": [
                {
                    "from": f"{t['name']}.{c['name']}",
                    "to": c["references"],
                    "cardinality": "N:1",
                }
                for t in tables
                for c in t["columns"]
                if c.get("references")
            ],
        },
        "en": {
            "title": m["title"][1],
            "scenario": scenario(m["title"][1], m["intro"][1], m["requirements"], m["questions"], "en"),
            "questions": [q[2] for q in m["questions"]],
            "constraints": [c[1] for c in m["constraints"]],
            "hints": [h[1] for h in m["hints"]],
            "editorial": "## Solution\n\n" + m["editorial"][1].strip(),
            "alternatives": [
                {"name": a[1], "description": a[3], "tradeoff": a[5]} for a in m["alternatives"]
            ],
            "entities": [e[2] for e in m["entities"]],
            "relationships": [r[4] for r in m["relationships"]],
            "antiPatterns": [a[2] for a in anti],
            "bonus": [b[2] for b in m["bonus"]],
        },
    }
    card = {
        "slug": m["slug"],
        "title": m["title"][0],
        "title_en": m["title"][1],
        "level": m["level"],
        "topic": m["topic"],
        "tags": list(m["tags"]),
        "summary": m["summary"][0],
        "summary_en": m["summary"][1],
        "points": list(m["points"]),
    }
    return exercise, card, problems


def main():
    exercises = load()
    slugs = [m["slug"] for m in exercises]
    assert len(slugs) == len(set(slugs)), "duplicate slugs"
    built, failed = [], False
    for m in exercises:
        exercise, card, problems = build(m)
        for p in problems:
            print(f"{m['slug']}: {p}")
        failed |= bool(problems)
        built.append((exercise, card))
    if failed:
        print("Not written.")
        raise SystemExit(1)
    practice = json.loads(PRACTICE.read_text(encoding="utf-8"))
    ours = {card["slug"] for _, card in built}
    practice["modeling"] = [c for c in practice["modeling"] if c.get("slug") not in ours]
    for exercise, card in built:
        (OUT / f"{exercise['slug']}.json").write_text(
            json.dumps(exercise, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        practice["modeling"].append(card)
    PRACTICE.write_text(json.dumps(practice, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{len(built)} exercises -> {OUT.relative_to(APP)}; {len(practice['modeling'])} cards")


if __name__ == "__main__":
    sys.exit(main())
