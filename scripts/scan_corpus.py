#!/usr/bin/env python3
"""Scan a corpus video (or many) into observations.

This is the full-automation engine. On CPU with llama.cpp it is slow (~90 s per
strip); the production path is the same loop with a vLLM/GPU backend tomorrow.

Usage:
    python3 scripts/scan_corpus.py --limit 5 --max-strips 4
    python3 scripts/scan_corpus.py --vid oV_C_iP6VjE_compost_tea_under_a_microscope --max-strips 2

Output per video: data/scan/<vid>/observations.json + strips/
Appends one row per video to data/scan/summary.csv. Resumable.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from bacillus.capture import extract_strips  # noqa: E402
from bacillus.perceive import observe  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CLI = Path.home() / "bin/llamacpp/llama-b12144/llama-mtmd-cli"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--inventory", default="data/inventory/manifest.csv")
    ap.add_argument("--out", default="data/scan")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--vid", default="", help="one video id (prefix match)")
    ap.add_argument("--max-strips", type=int, default=4)
    ap.add_argument("--every", type=float, default=30.0, help="seconds of footage per strip")
    ap.add_argument("--model", default=str(ROOT / "data/models/MiniCPM-V-4_7-1B-Q4_K_M.gguf"))
    ap.add_argument("--mmproj", default=str(ROOT / "data/models/mmproj-model-f16-4x.gguf"))
    ap.add_argument("--cli", default=str(DEFAULT_CLI))
    ap.add_argument("--schema", default=str(ROOT / "spec/observation.schema.json"))
    ap.add_argument("--resume", action="store_true", default=True)
    args = ap.parse_args()

    out_root = Path(args.out)
    out_root.mkdir(parents=True, exist_ok=True)
    summary_path = out_root / "summary.csv"
    new_summary = not summary_path.exists()
    with summary_path.open("a", newline="", encoding="utf-8") as sf:
        sw = csv.DictWriter(sf, fieldnames=["vid", "strips", "micrographs", "errors", "note"])
        if new_summary:
            sw.writeheader()

        rows = [r for r in csv.DictReader(Path(args.inventory).open(newline="", encoding="utf-8"))
                if not r.get("error")]
        rows.sort(key=lambda r: float(r.get("micrograph_score") or 0), reverse=True)
        if args.vid:
            rows = [r for r in rows if r["vid"].startswith(args.vid)]
        if args.limit:
            rows = rows[: args.limit]

        for n, row in enumerate(rows, 1):
            vid = row["vid"]
            video = Path(row["path"])
            vdir = out_root / vid
            if args.resume and (vdir / "observations.json").exists():
                print(f"[{n}/{len(rows)}] {vid[:50]} already done", flush=True)
                continue
            dur = float(row.get("duration_s") or 0)
            count = max(1, min(args.max_strips, int(dur / max(args.every, 1)) or 1))
            print(f"[{n}/{len(rows)}] {vid[:50]} ({dur:.0f}s, {count} strips)", flush=True)
            try:
                strips = extract_strips(video, vdir / "strips", count=count)
                obs, errors = [], 0
                for s in strips:
                    try:
                        o = observe(s["images"], args.model, args.mmproj, args.cli, args.schema)
                        o["strip_id"] = s["strip_id"]
                        o["t_s"] = s["t_s"]
                        obs.append(o)
                    except Exception as exc:
                        errors += 1
                        print(f"    strip {s['strip_id']} failed: {exc}", flush=True)
                (vdir / "observations.json").write_text(json.dumps(obs, indent=2) + "\n", encoding="utf-8")
                sw.writerow({"vid": vid, "strips": len(strips),
                             "micrographs": sum(1 for o in obs if o.get("is_micrograph")),
                             "errors": errors, "note": ""})
                sf.flush()
            except Exception as exc:
                print(f"    video failed: {exc}", flush=True)
                sw.writerow({"vid": vid, "strips": 0, "micrographs": 0, "errors": 1, "note": str(exc)[:120]})
                sf.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
