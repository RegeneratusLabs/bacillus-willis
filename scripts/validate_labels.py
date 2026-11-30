#!/usr/bin/env python3
"""Validate and merge the batch label files.

Checks every label against the expected key set and ranges, confirms the sample
IDs and counts match the batch manifest, then writes:

  data/labels/labels.json   merged, with batch and duplicate provenance
  data/labels/labels.csv    flat table for analysis

Exit code 1 if any batch is missing or invalid. Invalid rows are reported, never
silently dropped.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

ORDINAL = {
    "bacteria_density": (0, 4),
    "bacteria_diversity": (0, 3),
    "bacteria_activity": (0, 2),
    "fungi_presence": (0, 4),
    "hyphal_robustness": (0, 2),
    "fungal_network": (0, 2),
    "protozoa_types": (0, 4),
    "protozoa_activity": (0, 2),
    "aggregate_structure": (0, 3),
    "clutter": (0, 3),
}
BOOL = ["is_micrograph", "overlay", "ciliates_present", "nematodes_present", "rotifers_present"]
KEYS = ["sample_id"] + BOOL + list(ORDINAL) + ["confidence", "unsure_fields", "notes"]

FIELDS = ["sample_id", "batch", "dup_of"] + BOOL + list(ORDINAL) + ["confidence", "unsure_fields", "notes"]


def main() -> int:
    batches = json.loads(Path("data/calibration/batches.json").read_text())["batches"]
    problems: list[str] = []
    merged: list[dict] = []

    for b in batches:
        expected = [s["id"] for s in b["samples"]]
        path = Path(b["out"])
        if not path.exists():
            problems.append(f"{b['id']}: missing file {path}")
            continue
        try:
            rows = json.loads(path.read_text())
        except Exception as exc:
            problems.append(f"{b['id']}: unreadable JSON ({exc})")
            continue
        if not isinstance(rows, list):
            problems.append(f"{b['id']}: not a JSON array")
            continue
        if len(rows) != len(expected):
            problems.append(f"{b['id']}: {len(rows)} labels, expected {len(expected)}")
        got = [r.get("sample_id") for r in rows]
        if sorted(got) != sorted(expected):
            problems.append(f"{b['id']}: sample_id mismatch ({set(expected) ^ set(got)})")

        dup_of = next((s["dup_of"] for s in b["samples"] if s.get("dup_of")), None)
        for r in rows:
            if set(r.keys()) != set(KEYS):
                problems.append(f"{b['id']}/{r.get('sample_id')}: keys differ {sorted(set(r) ^ set(KEYS))}")
                continue
            bad = False
            for k, (lo, hi) in ORDINAL.items():
                v = r.get(k)
                if not isinstance(v, int) or not (lo <= v <= hi):
                    problems.append(f"{b['id']}/{r['sample_id']}: {k}={v!r} out of range")
                    bad = True
            for k in BOOL:
                if not isinstance(r.get(k), bool):
                    problems.append(f"{b['id']}/{r['sample_id']}: {k} not boolean")
                    bad = True
            if r.get("confidence") not in ("low", "medium", "high"):
                problems.append(f"{b['id']}/{r['sample_id']}: bad confidence")
                bad = True
            if not isinstance(r.get("unsure_fields"), list):
                problems.append(f"{b['id']}/{r['sample_id']}: unsure_fields not a list")
                bad = True
            if bad:
                continue
            merged.append({"sample_id": r["sample_id"], "batch": b["id"],
                           "dup_of": dup_of, **{k: r[k] for k in KEYS if k != "sample_id"}})

    Path("data/labels").mkdir(parents=True, exist_ok=True)
    Path("data/labels/labels.json").write_text(json.dumps(merged, indent=2) + "\n", encoding="utf-8")
    with Path("data/labels/labels.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS)
        w.writeheader()
        for r in merged:
            rr = dict(r)
            rr["unsure_fields"] = ";".join(rr.get("unsure_fields") or [])
            w.writerow(rr)

    print(json.dumps({
        "batches": len(batches),
        "labels": len(merged),
        "primary": sum(1 for r in merged if not r["dup_of"]),
        "duplicates": sum(1 for r in merged if r["dup_of"]),
        "problems": len(problems),
    }, indent=2))
    for p in problems[:30]:
        print(" -", p)
    return 0 if not problems else 1


if __name__ == "__main__":
    raise SystemExit(main())
