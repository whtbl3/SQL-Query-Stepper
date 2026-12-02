"""Merge Vietnamese briefs (the "vi" side) into datasets/interview_cases/briefs.json.

    python3 scripts/add_brief_vi.py vi_batch.json

The batch maps problem id -> {"goal": [...], "returns": [[column, text], ...], "rules": [...]}.
Columns must equal the English brief's, in order; the English side is never touched.
"""

import json
import sys
from pathlib import Path

BRIEFS = Path(__file__).resolve().parents[1] / "datasets/interview_cases/briefs.json"


def main(paths):
    data = json.loads(BRIEFS.read_text(encoding="utf-8"))
    for name in paths:
        for pid, vi in json.loads(Path(name).read_text(encoding="utf-8")).items():
            en = data["briefs"][pid]["en"]
            assert [c for c, _ in vi["returns"]] == [c for c, _ in en["returns"]], pid
            assert len(vi["rules"]) == len(en["rules"]) and len(vi["goal"]) == len(en["goal"]), pid
            data["briefs"][pid]["vi"] = vi
    BRIEFS.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    done = sum("vi" in b for b in data["briefs"].values())
    print(f"{done}/{len(data['briefs'])} briefs have Vietnamese")


main(sys.argv[1:])
