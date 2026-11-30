#!/usr/bin/env python3
"""Build the 150-sample calibration set from the corpus inventory.

Picks 150 videos stratified by micrograph-score quartile and channel, takes each
video's sharpest clean frame, then extracts from the source video:

  - one full-resolution frame (1024 px wide)
  - a three-frame strip (t, t+0.5 s, t+1.0 s) for movement cues

Output: data/calibration/{frames,strips}/ and data/calibration/samples.json

Usage:
    python3 scripts/build_calibration_set.py --n 150
"""

from __future__ import annotations

import argparse
import csv
import json
import random
import subprocess
from collections import defaultdict
from pathlib import Path

WIDTH = 1024
SEED = 20261127


def run(cmd: list[str], timeout: int = 120) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)


def load_csv(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--inventory", default="data/inventory")
    ap.add_argument("--out", default="data/calibration")
    ap.add_argument("--n", type=int, default=150)
    ap.add_argument("--min-sharpness", type=float, default=12.0)
    ap.add_argument("--min-duration", type=float, default=30.0)
    args = ap.parse_args()

    inv = Path(args.inventory)
    out = Path(args.out)
    (out / "frames").mkdir(parents=True, exist_ok=True)
    (out / "strips").mkdir(parents=True, exist_ok=True)

    manifest = {r["vid"]: r for r in load_csv(inv / "manifest.csv")}
    times = {(r["vid"], int(r["frame_index"])): float(r["t_s"]) for r in load_csv(inv / "frames.csv")}
    flags = load_csv(inv / "frame_flags.csv")

    best: dict[str, dict] = {}
    for f in flags:
        if "clean" not in f.get("flags", ""):
            continue
        vid = f["vid"]
        if vid not in manifest or manifest[vid].get("error"):
            continue
        sharp = float(f.get("sharpness") or 0)
        if sharp < args.min_sharpness:
            continue
        if float(manifest[vid].get("duration_s") or 0) < args.min_duration:
            continue
        idx = int(f["frame"].split("_")[1].split(".")[0]) - 1
        if (vid, idx) not in times:
            continue
        cur = best.get(vid)
        if cur is None or sharp > float(cur["sharpness"]):
            best[vid] = f

    eligible = list(best.values())
    eligible.sort(key=lambda f: float(f["overlay_score"]))
    n = min(args.n, len(eligible))
    quart = max(1, n // 4)

    # spread across the score range, preferring channel diversity inside each band
    scored = sorted(eligible, key=lambda f: float(manifest[f["vid"]]["micrograph_score"] or 0))
    bands = [scored[i * len(scored) // 4:(i + 1) * len(scored) // 4] for i in range(4)]
    rng = random.Random(SEED)
    per_band = max(1, n // 4)
    chosen: list[dict] = []
    seen_ch: set[str] = set()
    for band in bands:
        rng.shuffle(band)
        # prefer channels not yet represented, then fill
        ordered = sorted(band, key=lambda f: manifest[f["vid"]]["channel"] in seen_ch)
        taken = 0
        for f in ordered:
            if taken >= per_band:
                break
            chosen.append(f)
            seen_ch.add(manifest[f["vid"]]["channel"])
            taken += 1
    for f in sorted(eligible, key=lambda x: float(x["overlay_score"])):
        if len(chosen) >= n:
            break
        if f not in chosen:
            chosen.append(f)
    chosen = chosen[:n]

    samples = []
    for i, f in enumerate(chosen, 1):
        vid = f["vid"]
        meta = manifest[vid]
        idx = int(f["frame"].split("_")[1].split(".")[0]) - 1
        t = times[(vid, idx)]
        sid = f"smp_{i:04d}"
        frame_out = out / "frames" / f"{sid}.jpg"
        cp = run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-ss", f"{t:.3f}",
                  "-i", meta["path"], "-frames:v", "1", "-vf", f"scale={WIDTH}:-2",
                  "-q:v", "3", str(frame_out)], timeout=90)
        strip_dir = out / "strips" / sid
        strip_dir.mkdir(exist_ok=True)
        for k, dt in enumerate((0.0, 0.5, 1.0), 1):
            run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-ss", f"{t + dt:.3f}",
                 "-i", meta["path"], "-frames:v", "1", "-vf", f"scale={WIDTH}:-2",
                 "-q:v", "3", str(strip_dir / f"frame_{k}.jpg")], timeout=90)
        samples.append({
            "sample_id": sid,
            "vid": vid,
            "channel": meta["channel"],
            "video": meta["path"],
            "t_s": round(t, 2),
            "source_frame": f["frame"],
            "image": str(frame_out) if frame_out.exists() else "",
            "strip": [str(strip_dir / f"frame_{k}.jpg") for k in (1, 2, 3) if (strip_dir / f"frame_{k}.jpg").exists()],
            "micrograph_score": float(meta["micrograph_score"] or 0),
            "sharpness": float(f["sharpness"] or 0),
            "duration_s": float(meta["duration_s"] or 0),
        })
        if i % 25 == 0:
            print(f"extracted {i}/{n}", flush=True)

    (out / "samples.json").write_text(json.dumps(samples, indent=2) + "\n", encoding="utf-8")
    with_strip = sum(1 for s in samples if len(s["strip"]) == 3)
    print(json.dumps({"samples": len(samples), "with_full_strip": with_strip,
                      "channels": len({s['channel'] for s in samples}),
                      "score_range": [min(s['micrograph_score'] for s in samples), max(s['micrograph_score'] for s in samples)]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
