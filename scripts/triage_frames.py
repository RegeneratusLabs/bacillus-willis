#!/usr/bin/env python3
"""Flag sampled corpus frames: black, blown, blurry, overlay-likely.

The inventory sampled 8 frames per video. This pass measures each frame and
writes a per-frame manifest so the review UI can show the usable ones first.

The overlay score is a heuristic, not a detector. Burned-in captions and arrows
are usually bright, thin and high-contrast; microscope highlights can look the
same. It ranks frames for human review; it never deletes one.

Usage:
    python3 scripts/triage_frames.py --frames data/inventory/frames \
        --out data/inventory
"""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

from PIL import Image, ImageFilter, ImageStat

FIELDS = [
    "vid", "frame", "path", "brightness", "sharpness", "highlight_frac",
    "neutral_white_frac", "edge_density", "overlay_score", "flags",
]

BLACK = 10.0
BLOWN = 250.0
BLUR = 8.0
OVERLAY_HIGHLIGHT = 0.012
OVERLAY_EDGE = 0.045


def measure(path: Path) -> dict:
    img = Image.open(path).convert("RGB")
    if max(img.size) > 480:
        img.thumbnail((480, 480))
    gray = img.convert("L")
    w, h = gray.size
    n = w * h

    hist = gray.histogram()
    bright = sum(hist[236:]) / n
    # Neutral, very bright pixels are what burned-in white captions look like. It also
    # catches blown highlights, so it is a feature for later training, not a verdict.
    px = img.getdata()
    neutral = sum(1 for r, g, b in px if r > 235 and g > 235 and b > 235 and max(r, g, b) - min(r, g, b) < 14) / n
    edges = gray.filter(ImageFilter.FIND_EDGES)
    edge_hist = edges.histogram()
    edge_density = sum(edge_hist[40:]) / n

    overlay = 0.6 * min(1.0, bright / (OVERLAY_HIGHLIGHT * 3)) + 0.4 * min(1.0, edge_density / (OVERLAY_EDGE * 3))
    return {
        "brightness": round(ImageStat.Stat(gray).mean[0], 1),
        "sharpness": round(ImageStat.Stat(edges).stddev[0], 2),
        "highlight_frac": round(bright, 4),
        "neutral_white_frac": round(neutral, 4),
        "edge_density": round(edge_density, 4),
        "overlay_score": round(overlay, 3),
    }


def flags_for(m: dict) -> list[str]:
    out = []
    if m["brightness"] < BLACK:
        out.append("black")
    if m["brightness"] > BLOWN:
        out.append("blown")
    if m["sharpness"] < BLUR:
        out.append("blurry")
    if m["overlay_score"] >= 0.8:
        out.append("overlay_likely")
    if not out:
        out.append("clean")
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--frames", default="data/inventory/frames")
    ap.add_argument("--out", default="data/inventory")
    args = ap.parse_args()

    root = Path(args.frames)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    files = sorted(root.glob("*/*.jpg"))
    rows = []
    for i, f in enumerate(files, 1):
        try:
            m = measure(f)
            rows.append({
                "vid": f.parent.name,
                "frame": f.name,
                "path": str(f),
                **m,
                "flags": ";".join(flags_for(m)),
            })
        except Exception as exc:
            rows.append({"vid": f.parent.name, "frame": f.name, "path": str(f),
                         "flags": f"error:{str(exc)[:60]}"})
        if i % 500 == 0:
            print(f"{i}/{len(files)}", flush=True)

    with (out / "frame_flags.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)

    clean = [r for r in rows if "clean" in r.get("flags", "")]
    overlay = [r for r in rows if "overlay_likely" in r.get("flags", "")]
    black = [r for r in rows if "black" in r.get("flags", "")]
    blurry = [r for r in rows if "blurry" in r.get("flags", "")]
    by_vid: dict[str, list[dict]] = {}
    for r in rows:
        by_vid.setdefault(r["vid"], []).append(r)
    videos_clean = sum(1 for v in by_vid.values() if any("clean" in x.get("flags", "") for x in v))

    summary = {
        "frames": len(rows),
        "videos": len(by_vid),
        "videos_with_a_clean_frame": videos_clean,
        "clean": len(clean),
        "overlay_likely": len(overlay),
        "black": len(black),
        "blurry": len(blurry),
        "thresholds": {
            "black_brightness_below": BLACK,
            "blown_brightness_above": BLOWN,
            "blur_sharpness_below": BLUR,
            "overlay_highlight_min": OVERLAY_HIGHLIGHT,
            "overlay_edge_min": OVERLAY_EDGE,
        },
        "note": "overlay_score is a ranking heuristic for human review, not a detector.",
    }
    (out / "triage_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
