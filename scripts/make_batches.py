#!/usr/bin/env python3
"""Split the calibration set into labelling batches, with 30 blind duplicates.

Each batch has 10 samples (30 images). Duplicates use a different sample_id and sit
in their own batch, so the labeller cannot compare them side by side.

Output: data/calibration/batches.json
"""

from __future__ import annotations

import json
from pathlib import Path

OUT = Path("data/calibration/batches.json")
BATCH = 10
DUP_EVERY = 5  # 30 of 150


def main() -> int:
    samples = json.loads(Path("data/calibration/samples.json").read_text())
    primary = []
    for s in samples:
        primary.append({"id": s["sample_id"], "dup_of": None,
                         "images": [str(Path.cwd() / p) for p in s["strip"]]})

    dups = []
    for s in samples[::DUP_EVERY]:
        dups.append({"id": s["sample_id"] + "_dup", "dup_of": s["sample_id"],
                     "images": [str(Path.cwd() / p) for p in s["strip"]]})

    batches = []
    for i in range(0, len(primary), BATCH):
        batches.append({"id": f"b{len(batches)+1:02d}", "samples": primary[i:i + BATCH]})
    for i in range(0, len(dups), BATCH):
        batches.append({"id": f"b{len(batches)+1:02d}", "samples": dups[i:i + BATCH]})

    for b in batches:
        b["out"] = f"data/labels/{b['id']}.json"

    payload = {"batches": batches, "total_samples": len(primary) + len(dups),
               "primary": len(primary), "duplicates": len(dups)}
    OUT.write_text(json.dumps(payload, indent=2) + "\n")
    print(json.dumps({"batches": len(batches), "primary": len(primary),
                      "duplicates": len(dups), "images": (len(primary) + len(dups)) * 3}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
