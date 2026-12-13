"""Build System Design's nodes and questions (spec 067).

    python3 scripts/build_system.py           build
    python3 scripts/build_system.py --check   only check the content

Reads  scripts/system_content.py
Writes datasets/system/catalog.json          what the browser may see: no answers
       private/grading/system/answers.json   answers and explanations, by shown index

Ordering steps and the right side of matching are shuffled here, seeded by the item id, so
the browser never gets them in the answer's order and a rebuild gives the same order.
Vietnamese is required; English is optional until the en pass (owner, 2026-12-02).
"""

import importlib.util
import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "datasets/system/catalog.json"
ANSWERS = ROOT / "private/grading/system/answers.json"
LEVELS = ("Junior", "Middle", "Senior")
SKILLS = ("diagnosis", "reliability", "operations", "cost", "tradeoff", "governance", "modeling")
KINDS = ("single", "multi", "ordering", "matching", "case")
FIGURES = {
    "mo-normalization-split",
    "mo-star-layout",
    "mo-additive-measures",
    "mo-grain-levels",
    "mo-scd2-rows",
    "fd-window-partition",
    "fd-chunked-read",
    "fd-github-flow",
    "fd-docker-layers",
    "fd-pipefail",
    "bt-latency-spectrum",
    "bt-mr-vs-spark",
    "bt-skewed-shuffle",
    "bt-row-vs-column",
    "bt-engine-choice",
    "sv-semantic-layer",
    "sv-ratio-of-sums",
    "sv-import-vs-direct",
    "sv-reverse-etl",
    "sv-cache-layers",
    "pl-environments",
    "pl-slim-ci",
    "pl-terraform-flow",
    "pl-billing-models",
    "pl-storage-lifecycle",
    "cs-order-pipeline",
    "cs-clickstream",
    "cs-cdc-lakehouse",
    "cs-stock-alerts",
    "cs-erasure",
    "fmc-mechanism",
    "do-scope",
    "merger-merge",
    "smerge-order",
    "keyed-boundary",
    "tx-commit",
    "proxy-swap",
    "dlq-flow",
    "dedup-state",
    "late-window-route",
    "fixed-lookback",
    "dirty-partitions",
    "filter-reasons",
    "checkpoint-replay",
    "full-load-publish",
    "incremental-boundary",
    "cdc-bootstrap",
    "passthrough-version",
    "transformed-replica",
    "compact-files",
    "readiness-gate",
    "event-trigger-ledger",
    "static-join-versions",
    "dynamic-join-state",
    "wrapper-envelope",
    "metadata-path",
    "distributed-partials",
    "local-key-layout",
    "batch-session-carry",
    "stream-session-merge",
    "ordered-bins",
    "fifo-ack-gate",
    "local-sequence-retry",
    "isolated-version-handoff",
    "aligned-region-barrier",
    "unaligned-coverage",
    "parallel-shared-input",
    "exclusive-date-route",
    "single-run-state",
    "concurrent-day-lanes",
    "security-vertical-split",
    "security-overwrite-history",
    "security-access-boundary",
    "security-encryption-gates",
    "security-anon-release",
    "security-token-scope",
    "security-secret-rotation",
    "security-workload-identity",
    "storage-horizontal-pruning",
    "storage-vertical-columns",
    "storage-bucket-routing",
    "storage-sort-ranges",
    "storage-metadata-bounds",
    "storage-materialized-refresh",
    "storage-manifest-replay",
    "storage-normalized-entities",
    "storage-denormalized-revisions",
    "dq-awap-gate",
    "dq-constraints-boundary",
    "dq-schema-matrix",
    "dq-schema-transition",
    "dq-offline-segments",
    "dq-online-epoch",
    "obs-flow-progress",
    "obs-skew-distribution",
    "obs-lag-offsets",
    "obs-sla-clock",
    "obs-dataset-graph",
    "obs-field-row-lineage",
}
NODE_KINDS = ("group", "pattern")
REQUIRED = (
    "id",
    "kind",
    "node",
    "level",
    "skill",
    "minutes",
    "tags",
    "title",
    "prompt",
    "explain",
    "tradeoff",
    "objective",
)
OPTIONAL_TEXT = ("changes_when", "follow_up", "spoken")


# One module per pattern family after Idempotency (which lives in system_content.py).
FAMILY_MODULES = (
    "system_content_error_management",
    "system_content_ingestion",
    "system_content_data_value",
    "system_content_data_flow",
    "system_content_security",
    "system_content_storage",
    "system_content_data_quality",
    "system_content_observability",
)

# Areas and tools (spec 067 area/tool units), copied from specs/067-system-interview/incoming/.
UNIT_MODULES = (
    "system_content_modeling",
    "system_content_foundations",
    "system_content_batch",
    "system_content_serving",
    "system_content_platform",
    "system_content_cases",
    "system_content_dbt",
    "system_content_airflow",
    "system_content_spark",
    "system_content_kafka",
    "system_content_flink",
    "system_content_cdc",
    "system_content_lakehouse",
    "system_content_warehouse",
    "system_content_quality",
    "system_content_governance",
    "system_content_s3_oracle",
)


def load():
    """Idempotency from system_content.py, then each family module in FAMILY_MODULES."""
    sys.path.insert(0, str(ROOT / "scripts"))
    nodes, questions = [], []
    for name in ("system_content", *FAMILY_MODULES, *UNIT_MODULES):
        spec = importlib.util.spec_from_file_location(name, ROOT / f"scripts/{name}.py")
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        spec.loader.exec_module(module)
        nodes += module.NODES
        questions += module.QUESTIONS
    return nodes, questions


def _text(value) -> bool:
    return (
        isinstance(value, dict) and isinstance(value.get("vi"), str) and value["vi"].strip() != ""
    )


def problems(nodes, questions) -> list[str]:
    """Everything wrong with the content; empty when it may be built."""
    out = []
    node_ids = {n["id"] for n in nodes}
    for n in nodes:
        nid = n.get("id")
        for field in ("title", "summary", "reading"):
            if not _text(n.get(field)):
                out.append(f"{nid}: node needs {field}.vi")
        # "::fig <name>" lines must name a figure the frontend has (readingFigures.tsx).
        for text in (n.get("reading") or {}).values():
            for name in re.findall(r"^::fig (\S+)$", text, re.MULTILINE):
                if name not in FIGURES:
                    out.append(f"{nid}: unknown figure {name}")
        for src in n.get("sources", []):
            if not (src.get("title") and str(src.get("url", "")).startswith("https://")):
                out.append(f"{nid}: a source needs a title and an https url")
        if n.get("kind") not in NODE_KINDS:
            out.append(f"{nid}: node kind must be one of {NODE_KINDS}")
        if n.get("kind") == "pattern" and n.get("group") not in node_ids:
            out.append(f"{nid}: a pattern names its group")
        if n.get("kind") == "group":
            listed = [i for sub in n.get("subgroups", []) for i in sub.get("items", [])]
            for sub in n.get("subgroups", []):
                if not _text(sub.get("label")):
                    out.append(f"{nid}: a subgroup needs a label")
            for slug in listed:
                if f"{nid}/{slug}" not in node_ids:
                    out.append(f"{nid}: subgroup lists unknown pattern {slug}")
            for other in nodes:
                if other.get("group") == nid and other["id"].split("/")[-1] not in listed:
                    out.append(f"{nid}: pattern {other['id']} is in no subgroup")
    seen = set()
    for q in questions:
        qid = q.get("id", "?")
        if qid in seen:
            out.append(f"{qid}: duplicate id")
        seen.add(qid)
        if not qid.startswith("sys-"):
            out.append(f"{qid}: ids start with sys-")
        for field in REQUIRED:
            if field not in q:
                out.append(f"{qid}: missing {field}")
        if q.get("kind") not in KINDS:
            out.append(f"{qid}: kind must be one of {KINDS}")
            continue
        if q.get("node") not in node_ids:
            out.append(f"{qid}: unknown node {q.get('node')}")
        if q.get("level") not in LEVELS:
            out.append(f"{qid}: level must be one of {LEVELS}")
        if q.get("skill") not in SKILLS:
            out.append(f"{qid}: skill must be one of {SKILLS}")
        if not q.get("tags"):
            out.append(f"{qid}: needs at least one tag")
        hints = q.get("hints", [])
        if len(hints) > 3 or not all(_text(h) for h in hints):
            out.append(f"{qid}: at most 3 hints, each with vi text")
        for field in ("title", "prompt", "explain", "tradeoff", "objective"):
            if field in q and not _text(q[field]):
                out.append(f"{qid}: {field}.vi is empty")
        for field in OPTIONAL_TEXT:
            if field in q and not _text(q[field]):
                out.append(f"{qid}: {field}.vi is empty")
        for pitfall in q.get("pitfalls", []):
            if not _text(pitfall):
                out.append(f"{qid}: a pitfall has no vi text")
        kind = q["kind"]
        if kind in ("single", "multi"):
            out += _choice_problems(qid, q)
        if kind == "case":
            if q.get("level") != "Senior":
                out.append(f"{qid}: a case is Senior")
            reqs = q.get("requirements", [])
            if not reqs or any(len(r) != 2 or not all(_text(x) for x in r) for r in reqs):
                out.append(f"{qid}: requirements are (label, value) pairs")
            steps = q.get("steps", [])
            if not 3 <= len(steps) <= 8:
                out.append(f"{qid}: a case has 3 to 8 steps")
            for i, step in enumerate(steps):
                where = f"{qid} step {i}"
                if step.get("kind") not in ("single", "multi"):
                    out.append(f"{where}: kind is single or multi")
                    continue
                if not _text(step.get("prompt")) or not _text(step.get("criterion")):
                    out.append(f"{where}: needs prompt and criterion")
                if not isinstance(step.get("points"), int) or step["points"] <= 0:
                    out.append(f"{where}: needs positive points")
                out += _choice_problems(where, step)
            if sum(step.get("points", 0) for step in steps) != 100:
                out.append(f"{qid}: step points add up to 100")
        if kind == "ordering":
            steps, whys, must = q.get("steps", []), q.get("why", []), q.get("must", [])
            if not 3 <= len(steps) <= 8:
                out.append(f"{qid}: 3 to 8 steps")
            if len(whys) != len(steps) or not all(_text(w) for w in whys):
                out.append(f"{qid}: every step needs a why")
            if not all(_text(s) for s in steps):
                out.append(f"{qid}: a step has no vi text")
            if not must or any(
                len(p) != 2
                or not (0 <= p[0] < len(steps) and 0 <= p[1] < len(steps))
                or p[0] >= p[1]
                for p in must
            ):
                out.append(f"{qid}: must lists (before, after) step pairs in the written order")
        if kind == "matching":
            pairs = q.get("pairs", [])
            if not 3 <= len(pairs) <= 8:
                out.append(f"{qid}: 3 to 8 pairs")
            for i, p in enumerate(pairs):
                if not all(_text(p.get(k)) for k in ("left", "right", "why")):
                    out.append(f"{qid}: pair {i} needs left, right and why")
    return out


def _choice_problems(where: str, q: dict) -> list[str]:
    out = []
    kind, options = q.get("kind"), q.get("options", [])
    if not 3 <= len(options) <= 6:
        out.append(f"{where}: 3 to 6 options")
    for i, o in enumerate(options):
        if not _text(o.get("text")) or not _text(o.get("why")):
            out.append(f"{where}: option {i} needs text and why")
    correct = q.get("correct", [])
    if not correct or any(not 0 <= c < len(options) for c in correct):
        out.append(f"{where}: correct must name options")
    if kind == "single" and len(correct) != 1:
        out.append(f"{where}: a single question has one right option")
    if kind == "multi" and len(correct) < 2:
        out.append(f"{where}: a multi question has two or more right options")
    return out


def _shuffled(n: int, seed: str) -> list[int]:
    """A fixed order of range(n) that is never the identity (n >= 2)."""
    rng = random.Random(seed)
    order = list(range(n))
    while order == list(range(n)):
        rng.shuffle(order)
    return order


def build(nodes, questions):
    items, answers = [], {}
    for q in questions:
        keys = ("id", "kind", "node", "level", "skill", "minutes", "title", "prompt")
        shown = {k: q[k] for k in keys}
        # Hints are part of the attempt; tags and the objective could name the expected
        # pattern, so they come back only with the verdict.
        if q.get("hints"):
            shown["hints"] = q["hints"]
        key = {k: q[k] for k in ("explain", "tradeoff", *OPTIONAL_TEXT) if k in q}
        key["kind"] = q["kind"]
        key["objective"] = q["objective"]
        key["tags"] = q["tags"]
        if "pitfalls" in q:
            key["pitfalls"] = q["pitfalls"]
        if q["kind"] in ("single", "multi"):
            shown["options"] = [o["text"] for o in q["options"]]
            key["correct"] = sorted(q["correct"])
            key["why"] = [o["why"] for o in q["options"]]
        elif q["kind"] == "ordering":
            # shown[i] is written step order[i]; the answer is the shown indices in written order.
            order = _shuffled(len(q["steps"]), q["id"])
            shown["steps"] = [q["steps"][w] for w in order]
            at = {w: i for i, w in enumerate(order)}
            key["solution"] = [at[w] for w in range(len(order))]
            key["must"] = [[at[a], at[b]] for a, b in q["must"]]
            key["why"] = [q["why"][w] for w in order]
        elif q["kind"] == "case":
            # The rubric (criterion, points) and the answers stay on the server.
            shown["requirements"] = q["requirements"]
            shown["steps"] = [
                {
                    "kind": st["kind"],
                    "prompt": st["prompt"],
                    "options": [o["text"] for o in st["options"]],
                }
                for st in q["steps"]
            ]
            key["steps"] = [
                {
                    "criterion": st["criterion"],
                    "points": st["points"],
                    "correct": sorted(st["correct"]),
                    "why": [o["why"] for o in st["options"]],
                }
                for st in q["steps"]
            ]
        else:
            order = _shuffled(len(q["pairs"]), q["id"])
            shown["left"] = [p["left"] for p in q["pairs"]]
            shown["right"] = [q["pairs"][w]["right"] for w in order]
            at = {w: i for i, w in enumerate(order)}
            # For left i, the shown right index that belongs with it.
            key["solution"] = [at[i] for i in range(len(q["pairs"]))]
            key["why"] = [p["why"] for p in q["pairs"]]
        items.append(shown)
        answers[q["id"]] = key
    catalog = {
        "schema_version": 1,
        "nodes": [
            {**n, "items": [q["id"] for q in questions if q["node"] == n["id"]]} for n in nodes
        ],
        "items": items,
    }
    return catalog, answers


def main():
    nodes, questions = load()
    found = problems(nodes, questions)
    if found:
        print("\n".join(found), file=sys.stderr)
        sys.exit(1)
    if "--check" in sys.argv:
        print(f"ok: {len(nodes)} nodes, {len(questions)} questions")
        return
    catalog, answers = build(nodes, questions)
    for path, data in ((CATALOG, catalog), (ANSWERS, answers)):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"built: {len(nodes)} nodes, {len(questions)} questions")


if __name__ == "__main__":
    main()
