#!/usr/bin/env python3
"""Run the deterministic rubric scorer over the merged labels.

Writes data/labels/decisions.json and prints the stage distribution. Every decision
is validated against spec/decision.schema.json before it is written.
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

from jsonschema import Draft202012Validator

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from bacillus.rubric import assess  # noqa: E402


def main() -> int:
    rows = json.loads(Path("data/labels/labels.json").read_text())
    primary = [r for r in rows if not r["dup_of"] and r["is_micrograph"]]
    schema = json.loads(Path("spec/decision.schema.json").read_text())
    validator = Draft202012Validator(schema)

    decisions, bad = [], 0
    for r in primary:
        d = assess(r, provenance={
            "perception_model": "deepseek-labeller-test",
            "decision_model": "deterministic-groups",
            "prompt_version": "2026-11-28.1",
            "created_at": "2026-11-28T07:40:00+10:00",
        })
        errors = list(validator.iter_errors(d))
        if errors:
            bad += 1
            print(f"{r['sample_id']}: {errors[0].message}")
            continue
        d["sample_id"] = r["sample_id"]
        d["overlay"] = r["overlay"]
        decisions.append(d)

    Path("data/labels/decisions.json").write_text(json.dumps(decisions, indent=2) + "\n")
    bacteria = Counter(d["groups"]["bacteria"]["abundance"] for d in decisions)
    fungi = Counter(d["groups"]["fungi"]["abundance"] for d in decisions)
    protozoa = Counter(d["groups"]["protozoa"]["types"] for d in decisions)
    balance = Counter(d["balance"]["label"] for d in decisions)
    level = Counter(d["uncertainty"]["level"] for d in decisions)
    print(json.dumps({
        "decisions": len(decisions),
        "skipped_non_micrograph": sum(1 for r in rows if not r["dup_of"] and not r["is_micrograph"]),
        "schema_failures": bad,
        "bacteria_abundance": dict(sorted(bacteria.items())),
        "fungi_abundance": dict(sorted(fungi.items())),
        "protozoa_types": dict(sorted(protozoa.items())),
        "balance": dict(balance),
        "uncertainty": dict(level),
        "overlay_share": round(sum(1 for d in decisions if d["overlay"]) / max(len(decisions), 1), 3),
    }, indent=2))
    return 0 if not bad else 1


if __name__ == "__main__":
    raise SystemExit(main())
