#!/usr/bin/env python3
"""Write one self-contained instruction file per labelling batch.

Each file holds the rubric, the sample paths and the output path, so a subagent
only needs to read it and follow it. Keeps the orchestration prompt tiny.

Output: data/calibration/prompts/bNN.txt
"""

from __future__ import annotations

import json
from pathlib import Path

RUBRIC = """You are a soil microscopy observer labelling frames for a dataset. Work only from the images.
Do not identify species, do not count individual organisms, do not estimate biomass or
micrometres, and do not judge ecological succession.

For each sample you have three frames of the same field of view, about half a second apart.
Use movement between frames to judge activity and protozoa.

Score each field on these bands:

- bacteria_density: 0 none visible, 1 sparse (must search), 2 adequate, 3 dense (haze), 4 very dense (dominates)
- bacteria_diversity: 0 uniform/cannot tell, 1 one or two shapes, 2 several shapes, 3 many shapes
- bacteria_activity: 0 none, 1 drifting/vibrating, 2 clear directed movement
- fungi_presence: 0 none, 1 traces (thin pale strands), 2 scattered, 3 frequent, 4 dominant
- hyphal_robustness: 0 thin/pale only, 1 mixed, 2 thick and/or dark strands
- fungal_network: 0 none, 1 fragments/short strands, 2 connected network or long strands
- protozoa_types: 0 none, 1 = 1-2 types, 2 = 3-4 types, 3 = 5-10 types, 4 = >10 types. Count TYPES not individuals.
- protozoa_activity: 0 none, 1 slow/occasional, 2 active between frames
- ciliates_present / nematodes_present / rotifers_present: true only if clearly visible
- aggregate_structure: 0 loose/cluttered, 1 some stronger darker aggregates, 2 organised with open space, 3 large dark aggregates dominate with clean open space
- clutter: 0 clean, 1 some debris, 2 much debris, 3 heavily obscured
- is_micrograph: false if the image is not a microscope image of soil/compost (a person, title card, diagram, landscape)
- overlay: true if there is burned-in text, a scale bar, arrows, circles or an inset
- confidence: low / medium / high for the sample overall
- unsure_fields: list any field names you found genuinely ambiguous
- notes: one short sentence on what you actually see

Read the three images for each sample with the read_image tool. Batch the read calls where
possible. Judge the field as a whole, not the most interesting object.
"""

KEYS = ("sample_id, is_micrograph, overlay, bacteria_density, bacteria_diversity, "
        "bacteria_activity, fungi_presence, hyphal_robustness, fungal_network, "
        "protozoa_types, protozoa_activity, ciliates_present, nematodes_present, "
        "rotifers_present, aggregate_structure, clutter, confidence, unsure_fields, notes")


def main() -> int:
    root = Path.cwd()
    data = json.loads(Path("data/calibration/batches.json").read_text())
    outdir = Path("data/calibration/prompts")
    outdir.mkdir(parents=True, exist_ok=True)

    for b in data["batches"]:
        lines = [RUBRIC, f"Samples in this batch ({len(b['samples'])}):"]
        for i, s in enumerate(b["samples"], 1):
            lines.append(f"{i}. {s['id']}")
            for img in s["images"]:
                lines.append(f"   {img}")
        out = (root / b["out"]).as_posix()
        lines.append("")
        lines.append(f"Write a single JSON array of exactly {len(b['samples'])} objects to:")
        lines.append(f"  {out}")
        lines.append("Use the write tool. No markdown fences, no commentary in the file.")
        lines.append("Each object must have exactly these keys:")
        lines.append(KEYS)
        lines.append("")
        lines.append(f"Then reply with one short line: wrote {len(b['samples'])} labels to {out}")
        (outdir / f"{b['id']}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"wrote {len(data['batches'])} prompt files to {outdir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
