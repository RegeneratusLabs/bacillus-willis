#!/usr/bin/env python3
"""Import the browser's human review export and compare it with the model labels.

The review page writes one JSON object per line:
  {"sample_id": "...", "values": {...}, "verdict": "correct|wrong|not_microscope",
   "note": "...", "reviewed_at": "..."}

This validates the values, merges them with the model labels, and reports per-field
agreement plus the group-level comparison. It does not modify the model labels.

Usage:
    python3 scripts/import_human_review.py --input ~/Downloads/human_group_review.jsonl
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

ORDINAL = {
    "bacteria_density": (0, 4), "bacteria_diversity": (0, 3), "bacteria_activity": (0, 2),
    "fungi_presence": (0, 4), "hyphal_robustness": (0, 2), "fungal_network": (0, 2),
    "protozoa_types": (0, 4), "protozoa_activity": (0, 2),
    "aggregate_structure": (0, 3), "clutter": (0, 3),
}
BOOLS = ["is_micrograph", "overlay", "ciliates_present", "nematodes_present", "rotifers_present"]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input", default=str(Path.home() / "Downloads/human_group_review.jsonl"))
    ap.add_argument("--labels", default="data/labels/labels.json")
    ap.add_argument("--out", default="data/labels")
    args = ap.parse_args()

    src = Path(args.input).expanduser()
    if not src.exists():
        print(f"no export found at {src}", file=sys.stderr)
        print("In the review page, click 'Export corrections' and point --input at the download.",
              file=sys.stderr)
        return 2

    model = {r["sample_id"]: r for r in json.loads(Path(args.labels).read_text()) if not r["dup_of"]}
    human = []
    problems = []
    for line in src.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            rec = json.loads(line)
        except Exception as exc:
            problems.append(f"unreadable line: {exc}")
            continue
        sid = rec.get("sample_id")
        values = rec.get("values") or {}
        if sid not in model:
            problems.append(f"{sid}: not in model labels")
            continue
        bad = False
        for f, (lo, hi) in ORDINAL.items():
            v = values.get(f)
            if not isinstance(v, int) or not (lo <= v <= hi):
                problems.append(f"{sid}: {f}={v!r} out of range")
                bad = True
        for f in BOOLS:
            if not isinstance(values.get(f), bool):
                problems.append(f"{sid}: {f} not boolean")
                bad = True
        if bad:
            continue
        human.append({"sample_id": sid, "values": values,
                      "verdict": rec.get("verdict", ""), "note": rec.get("note", ""),
                      "reviewed_at": rec.get("reviewed_at", "")})

    # one record per sample: last export wins
    dedup = {h["sample_id"]: h for h in human}
    human = list(dedup.values())
    if not human:
        print("no valid human records", file=sys.stderr)
        return 1

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "human_labels.json").write_text(json.dumps(human, indent=2) + "\n", encoding="utf-8")

    stats = {}
    for f in list(ORDINAL) + BOOLS:
        n = len(human)
        if f in ORDINAL:
            exact = sum(1 for h in human if h["values"][f] == model[h["sample_id"]][f])
            within = sum(1 for h in human if abs(h["values"][f] - model[h["sample_id"]][f]) <= 1)
            stats[f] = {"n": n, "exact": round(exact / n, 3), "within_1": round(within / n, 3)}
        else:
            same = sum(1 for h in human if h["values"][f] == model[h["sample_id"]][f])
            stats[f] = {"n": n, "exact": round(same / n, 3)}

    # group-level comparison using the same deterministic assessor
    from bacillus.rubric import assess
    model_bal, human_bal = Counter(), Counter()
    for h in human:
        m = assess(model[h["sample_id"]])
        g = assess(h["values"])
        model_bal[m["balance"]["label"]] += 1
        human_bal[g["balance"]["label"]] += 1
    balance_agree = sum(1 for h in human
                        if assess(model[h["sample_id"]])["balance"]["label"]
                        == assess(h["values"])["balance"]["label"])

    result = {
        "reviewed": len(human),
        "verdicts": dict(Counter(h["verdict"] for h in human)),
        "field_agreement": stats,
        "balance_model": dict(model_bal),
        "balance_human": dict(human_bal),
        "balance_agreement": round(balance_agree / len(human), 3),
        "problems": problems,
    }
    (out / "human_vs_model.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")

    print(json.dumps({k: result[k] for k in ("reviewed", "verdicts", "balance_agreement", "problems")},
                     indent=2))
    print("\nfield                      exact  within1")
    for f, v in stats.items():
        w = f"  {v['within_1']:.2f}" if "within_1" in v else "     -"
        print(f"{f:26} {v['exact']:.2f}{w}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
