"""Shared editorial checks for the English interview brief and its reference output."""

import json


def brief_problems(case, brief, expected):
    problems = []
    columns = [column for column, _ in brief["returns"]]
    if columns != expected.get("columns"):
        problems.append(f"{case['id']}: returns {columns} != {expected.get('columns')}")
    if not brief["goal"] or not all(text for _, text in brief["returns"]):
        problems.append(f"{case['id']}: empty goal or column text")
    # A rounded answer must say so (2026-11-27, owner: "đề nào cần làm tròn thì bảo cần
    # làm tròn"): the grader keeps six decimals, so an unrounded value would fail.
    if "round(" in (case.get("solution") or "").lower().replace(" (", "(") and "round" not in (
        json.dumps(brief).lower()
    ):
        problems.append(f"{case['id']}: the answer rounds but the brief never says so")
    order_words = ("sort", "order")
    if not any(word in rule.lower() for rule in brief["rules"] for word in order_words):
        problems.append(f"{case['id']}: no rule about row order")
    return problems
