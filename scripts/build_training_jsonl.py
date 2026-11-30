#!/usr/bin/env python3
"""Convert merged labels into an ms-swift-style VLM training set.

Each record: three images, the observation prompt, and the labeller's JSON as the
target. Split is by sample_id so frames from one field never straddle train/val.

Output: data/train/{train,val}.jsonl and data/train/dataset_info.json

NOTE: the exact ms-swift VLM record format can change between releases. This is the
documented shape as of 2026-11; check it against the installed version before a run.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

KEYS = ["is_micrograph", "overlay", "bacteria_density", "bacteria_diversity",
        "bacteria_activity", "fungi_presence", "hyphal_robustness", "fungal_network",
        "protozoa_types", "protozoa_activity", "ciliates_present", "nematodes_present",
        "rotifers_present", "aggregate_structure", "clutter", "confidence",
        "unsure_fields", "notes"]

PROMPT = """You are a soil microscopy observer. The three images are the same field of view about half a second apart. Report only what is visible. Never identify species, never count individuals, never estimate biomass or micrometres, never judge succession.

Bands: bacteria_density 0-4 (none..dominates); bacteria_diversity 0-3; bacteria_activity 0-2; fungi_presence 0-4; hyphal_robustness 0-2 (thin/pale..thick/dark); fungal_network 0-2; protozoa_types 0-4 (none, 1-2, 3-4, 5-10, >10 types, counting types not individuals); protozoa_activity 0-2; aggregate_structure 0-3 (loose..large dark aggregates with open space); clutter 0-3; ciliates/nematodes/rotifers_present booleans; is_micrograph false if not a microscope image of soil/compost; overlay true for burned-in text, scale bars, arrows or insets.

Return one JSON object with exactly these keys: """ + ", ".join(KEYS) + "."


def is_val(sample_id: str) -> bool:
    h = hashlib.md5(sample_id.encode()).hexdigest()
    return int(h[:8], 16) % 7 == 0  # ~14%


def main() -> int:
    labels = {r["sample_id"]: r for r in json.loads(Path("data/labels/labels.json").read_text()) if not r["dup_of"]}
    samples = {s["sample_id"]: s for s in json.loads(Path("data/calibration/samples.json").read_text())}
    out = Path("data/train")
    out.mkdir(parents=True, exist_ok=True)

    splits = {"train": [], "val": []}
    skipped = 0
    for sid, lab in labels.items():
        s = samples.get(sid)
        if not s or len(s.get("strip") or []) != 3:
            skipped += 1
            continue
        images = [str(Path(p).resolve()) for p in s["strip"]]
        if not all(Path(p).exists() for p in images):
            skipped += 1
            continue
        target = {k: lab[k] for k in KEYS}
        rec = {
            "messages": [
                {"role": "user", "content": "<image><image><image>\n" + PROMPT},
                {"role": "assistant", "content": json.dumps(target, ensure_ascii=False)},
            ],
            "images": images,
            "sample_id": sid,
        }
        splits["val" if is_val(sid) else "train"].append(rec)

    for name, recs in splits.items():
        with (out / f"{name}.jsonl").open("w", encoding="utf-8") as fh:
            for r in recs:
                fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    info = {"train": len(splits["train"]), "val": len(splits["val"]), "skipped": skipped,
            "target_keys": KEYS, "note": "ms-swift VLM record format; verify against the installed version."}
    (out / "dataset_info.json").write_text(json.dumps(info, indent=2) + "\n")
    print(json.dumps(info, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
