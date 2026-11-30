#!/usr/bin/env python3
"""End-to-end: microscope video -> strips -> observations -> decision -> report.

Example:
    python3 scripts/analyze_video.py "/path/video.mp4" --strips 3

CPU inference is slow (~90 s per strip for the 1B model). This is a skeleton for
the pipeline and a demo, not the production throughput path.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from bacillus.aggregate import aggregate  # noqa: E402
from bacillus.capture import extract_strips  # noqa: E402
from bacillus.perceive import observe  # noqa: E402
from bacillus.report import to_html, to_text  # noqa: E402
from bacillus.rubric import assess  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CLI = Path.home() / "bin/llamacpp/llama-b12144/llama-mtmd-cli"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--strips", type=int, default=3)
    ap.add_argument("--width", type=int, default=1024)
    ap.add_argument("--model", default=str(ROOT / "data/models/MiniCPM-V-4_7-1B-Q4_K_M.gguf"))
    ap.add_argument("--mmproj", default=str(ROOT / "data/models/mmproj-model-f16-4x.gguf"))
    ap.add_argument("--cli", default=str(DEFAULT_CLI))
    ap.add_argument("--schema", default=str(ROOT / "spec/observation.schema.json"))
    ap.add_argument("--out", default="")
    ap.add_argument("--skip-vlm", action="store_true", help="only extract strips (debug)")
    ap.add_argument("--magnification", default="unknown", help="what the user says the scope was set to")
    args = ap.parse_args()

    video = Path(args.video).expanduser().resolve()
    if not video.exists():
        print(f"not found: {video}", file=sys.stderr)
        return 2
    out = Path(args.out) if args.out else ROOT / "data/runs" / video.stem
    out.mkdir(parents=True, exist_ok=True)

    print(f"video: {video}")
    strips = extract_strips(video, out / "strips", count=args.strips, width=args.width)
    print(f"strips: {len(strips)}")
    if args.skip_vlm:
        (out / "strips.json").write_text(json.dumps(strips, indent=2) + "\n")
        return 0

    observations = []
    for i, s in enumerate(strips, 1):
        print(f"[{i}/{len(strips)}] observing {s['strip_id']} at {s['t_s']}s ...", flush=True)
        try:
            obs = observe(s["images"], args.model, args.mmproj, args.cli, args.schema)
            obs["strip_id"] = s["strip_id"]
            obs["t_s"] = s["t_s"]
            observations.append(obs)
            print(f"    micrograph={obs.get('is_micrograph')} bacteria={obs.get('bacteria_density')} "
                  f"fungi={obs.get('fungi_presence')} protozoa={obs.get('protozoa_types')}", flush=True)
        except Exception as exc:
            print(f"    failed: {exc}", flush=True)

    (out / "observations.json").write_text(json.dumps(observations, indent=2) + "\n", encoding="utf-8")
    agg = aggregate(observations)
    if agg is None:
        print("no strip was judged a micrograph; nothing to report", file=sys.stderr)
        return 1
    (out / "aggregate.json").write_text(json.dumps(agg, indent=2) + "\n", encoding="utf-8")

    decision = assess(agg, provenance={
        "perception_model": "MiniCPM-V-4.7-1B-Q4_K_M",
        "decision_model": "deterministic-groups",
        "prompt_version": "2026-11-28.1",
        "created_at": "2026-11-28T07:45:00+10:00",
    })
    if agg.get("gate_warning"):
        decision["uncertainty"]["level"] = "high"
        if "could not confirm this is microscope imagery" not in decision["uncertainty"]["reasons"]:
            decision["uncertainty"]["reasons"].insert(0, "could not confirm this is microscope imagery")
    (out / "decision.json").write_text(json.dumps(decision, indent=2) + "\n", encoding="utf-8")

    meta = {"magnification": args.magnification, "fields": agg.get("strips_total", 0), "video": video.name}
    (out / "report.txt").write_text(to_text(decision, meta), encoding="utf-8")
    (out / "report.html").write_text(to_html(decision, meta), encoding="utf-8")

    print("\n" + to_text(decision, meta))
    print(f"written: {out}/report.html")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
