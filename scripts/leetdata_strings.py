"""The strings of a LeetData modeling problem that are shown to the reader, as flat keys
(spec 052). Shared by the translation export and the importer."""

from __future__ import annotations


def strings_of(p: dict) -> dict[str, str]:
    out: dict[str, str] = {"title": p["title"], "scenario": p["scenario"]}
    for i, q in enumerate(p.get("businessQuestions", [])):
        out[f"bq.{i}"] = q["question"]
    for i, c in enumerate(p.get("constraints", [])):
        out[f"constraint.{i}"] = c
    for i, h in enumerate(p.get("hints", [])):
        out[f"hint.{i}"] = h
    for i, a in enumerate(p.get("alternativeApproaches", [])):
        for k in ("name", "description", "tradeoff"):
            if a.get(k):
                out[f"alt.{i}.{k}"] = a[k]
    out["editorial"] = p.get("editorial", "")
    rules = p.get("validationRules", {})
    for i, e in enumerate(rules.get("requiredEntities", [])):
        out[f"ent.{i}"] = e["description"]
    for i, r in enumerate(rules.get("requiredRelationships", [])):
        out[f"rel.{i}"] = r["description"]
    for i, a in enumerate(rules.get("antiPatterns", [])):
        out[f"anti.{i}"] = a["check"]
    for i, b in enumerate(rules.get("bonusCriteria", [])):
        out[f"bonus.{i}"] = b["description"]
    return out
