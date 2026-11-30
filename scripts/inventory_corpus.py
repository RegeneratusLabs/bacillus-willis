#!/usr/bin/env python3
"""Inventory a microscope-video corpus before any labelling or training.

For every video it records technical metadata and samples N evenly spaced frames,
then measures simple image statistics (sharpness, brightness, saturation,
vignette) to triage which footage is worth looking at. The micrograph score is a
HEURISTIC for sorting a queue, not a classifier. A human still decides.

Usage:
    python3 scripts/inventory_corpus.py \
        --corpus /media/josh/MY_PASSPORT/augury-microbe-corpus \
        --out data/inventory

Outputs (under --out):
    manifest.csv   one row per video
    frames.csv     one row per sampled frame
    summary.json   totals and triage counts
    frames/<vid>/  the sampled JPEGs

Requires: ffmpeg + ffprobe on PATH, Pillow.
Resumable: videos already in manifest.csv are skipped unless --force.
"""

from __future__ import annotations

import argparse
import csv
import json
import shutil
import subprocess
import sys
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from PIL import Image, ImageFilter, ImageStat

VIDEO_EXTS = {".mp4", ".mov", ".mkv", ".webm", ".avi", ".m4v", ".mpg", ".mpeg"}
MANIFEST_FIELDS = [
    "vid", "path", "channel", "duration_s", "width", "height", "fps", "codec",
    "size_mb", "frames_sampled", "frames_usable", "sharpness_median", "sharp_fraction",
    "brightness_median", "saturation_median", "vignette_ratio",
    "micrograph_score", "error",
]
FRAME_FIELDS = [
    "vid", "frame_index", "t_s", "path", "sharpness", "brightness",
    "saturation", "vignette_ratio", "micrograph_score",
]

_print_lock = threading.Lock()


def log(msg: str) -> None:
    with _print_lock:
        print(msg, flush=True)


def run(cmd: list[str], timeout: int = 120) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)


def probe(path: Path) -> dict:
    """Return normalised video metadata, or raise."""
    cp = run([
        "ffprobe", "-v", "error", "-print_format", "json",
        "-show_format", "-show_streams", str(path),
    ], timeout=60)
    if cp.returncode != 0:
        raise RuntimeError(cp.stderr.strip()[:300] or "ffprobe failed")
    data = json.loads(cp.stdout)
    streams = [s for s in data.get("streams", []) if s.get("codec_type") == "video"]
    if not streams:
        raise RuntimeError("no video stream")
    v = streams[0]
    fmt = data.get("format", {})

    def as_float(x, default=0.0):
        try:
            return float(x)
        except (TypeError, ValueError):
            return default

    fps = 0.0
    for key in ("avg_frame_rate", "r_frame_rate"):
        raw = v.get(key) or ""
        if "/" in raw:
            num, den = raw.split("/", 1)
            try:
                if float(den):
                    fps = float(num) / float(den)
                    break
            except ValueError:
                pass
    duration = as_float(fmt.get("duration")) or as_float(v.get("duration"))
    return {
        "duration_s": round(duration, 2),
        "width": int(v.get("width") or 0),
        "height": int(v.get("height") or 0),
        "fps": round(fps, 2),
        "codec": v.get("codec_name") or "",
        "size_mb": round(as_float(fmt.get("size")) / 1_048_576, 2),
    }


def extract_frames(path: Path, outdir: Path, n: int, duration: float) -> list[float]:
    """Extract up to n frames by seeking, not by decoding the whole video.

    Input seeking (-ss before -i) is keyframe-accurate and fast; decoding a 30-minute
    video to grab eight frames is not. Returns the timestamps actually captured.
    """
    outdir.mkdir(parents=True, exist_ok=True)
    for old in outdir.glob("frame_*.jpg"):
        old.unlink()
    start = duration * 0.03 if duration else 0.0
    span = max(duration - start, 1.0) if duration else 10.0 * n
    interval = max(span / max(n, 1), 0.5)
    times: list[float] = []
    for i in range(n):
        t = start + i * interval
        if duration:
            t = min(t, max(duration - 0.2, 0.0))
        out = outdir / f"frame_{i + 1:03d}.jpg"
        cp = run([
            "ffmpeg", "-v", "error", "-nostdin", "-y",
            "-ss", f"{t:.3f}", "-i", str(path),
            "-frames:v", "1", "-vf", "scale=480:-1", "-q:v", "4", str(out),
        ], timeout=90)
        if cp.returncode == 0 and out.exists() and out.stat().st_size > 0:
            times.append(round(t, 2))
        else:
            out.unlink(missing_ok=True)
    return times


def corner_vs_centre(img: Image.Image) -> float:
    """Brightness ratio of corners to centre. < ~0.8 suggests a circular eyepiece field."""
    g = img.convert("L")
    w, h = g.size
    cw, ch = int(w * 0.4), int(h * 0.4)
    cx, cy = (w - cw) // 2, (h - ch) // 2
    centre = ImageStat.Stat(g.crop((cx, cy, cx + cw, cy + ch))).mean[0]
    pw, ph = max(1, int(w * 0.15)), max(1, int(h * 0.15))
    patches = [
        g.crop((0, 0, pw, ph)), g.crop((w - pw, 0, w, ph)),
        g.crop((0, h - ph, pw, h)), g.crop((w - pw, h - ph, w, h)),
    ]
    corner = sum(ImageStat.Stat(p).mean[0] for p in patches) / len(patches)
    return round(corner / centre, 3) if centre else 1.0


def measure(path: Path) -> dict:
    """Sharpness / brightness / saturation / vignette for one frame."""
    img = Image.open(path).convert("RGB")
    if max(img.size) > 480:
        img.thumbnail((480, 480))

    gray = img.convert("L")
    edges = gray.filter(ImageFilter.FIND_EDGES)
    sat = img.convert("HSV")
    return {
        "sharpness": round(ImageStat.Stat(edges).stddev[0], 2),
        "brightness": round(ImageStat.Stat(gray).mean[0], 1),
        "saturation": round(ImageStat.Stat(sat).mean[1], 1),
        "vignette_ratio": corner_vs_centre(img),
    }


def micrograph_score(stats: dict) -> float:
    """Heuristic 0-1. Circular field, low saturation and real texture raise it."""
    v = stats["vignette_ratio"]
    s = stats["saturation"]
    e = stats["sharpness"]
    vig = 1.0 if v < 0.70 else (0.5 if v < 0.85 else 0.0)
    col = 1.0 if s < 50 else (0.5 if s < 80 else 0.0)
    tex = 1.0 if e > 15 else (0.5 if e > 8 else 0.0)
    base = 0.45 * vig + 0.25 * col + 0.30 * tex
    # Saturated images are graphics, title cards or colour charts, not brightfield smears.
    penalty = 1.0 if s < 80 else (0.6 if s < 150 else 0.25)
    return round(base * penalty, 3)


def median(xs: list[float]) -> float:
    xs = sorted(xs)
    if not xs:
        return 0.0
    m = len(xs) // 2
    return round((xs[m] if len(xs) % 2 else (xs[m - 1] + xs[m]) / 2), 2)


def inventory_one(path: Path, root: Path, out: Path, n_frames: int) -> tuple[dict, list[dict]]:
    vid = path.stem
    try:
        rel = path.relative_to(root)
        channel = rel.parts[1] if len(rel.parts) > 2 else ""
    except ValueError:
        channel = ""

    row = {k: "" for k in MANIFEST_FIELDS}
    row.update({"vid": vid, "path": str(path), "channel": channel, "error": ""})
    frames: list[dict] = []

    try:
        meta = probe(path)
        row.update({k: meta[k] for k in ("duration_s", "width", "height", "fps", "codec", "size_mb")})
        frame_dir = out / "frames" / vid
        times = extract_frames(path, frame_dir, n_frames, meta["duration_s"] or 0)
        files = sorted(frame_dir.glob("frame_*.jpg"))

        for i, f in enumerate(files):
            st = measure(f)
            st["micrograph_score"] = micrograph_score(st)
            frames.append({
                "vid": vid,
                "frame_index": i,
                "t_s": times[i] if i < len(times) else round(i * 10, 2),
                "path": str(f),
                **st,
            })

        usable = [f for f in frames if 5 < f["brightness"] < 250]
        if usable:
            sharp = [f["sharpness"] for f in usable]
            bright = [f["brightness"] for f in usable]
            sats = [f["saturation"] for f in usable]
            vg = [f["vignette_ratio"] for f in usable]
            row.update({
                "frames_sampled": len(frames),
                "frames_usable": len(usable),
                "sharpness_median": median(sharp),
                "sharp_fraction": round(sum(1 for x in sharp if x > 8) / len(sharp), 2),
                "brightness_median": median(bright),
                "saturation_median": median(sats),
                "vignette_ratio": median(vg),
                "micrograph_score": median([f["micrograph_score"] for f in usable]),
            })
        else:
            row["error"] = "no frames extracted" if not frames else "no usable frames (black or blown)"
    except Exception as exc:  # keep going; one bad file must not stop the run
        row["error"] = str(exc)[:300]
    return row, frames


def load_done(manifest: Path) -> set[str]:
    if not manifest.exists():
        return set()
    with manifest.open(newline="", encoding="utf-8") as fh:
        return {r["vid"] for r in csv.DictReader(fh) if r.get("vid") and not r.get("error")}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--corpus", default="/media/josh/MY_PASSPORT/augury-microbe-corpus",
                    help="corpus root (default: the Passport drive)")
    ap.add_argument("--out", default="data/inventory", help="output directory")
    ap.add_argument("--subdir", default="videos",
                    help="scan only this subdirectory of the corpus (default 'videos'; pass '' for everything)")
    ap.add_argument("--frames", type=int, default=12, help="frames sampled per video (default 12)")
    ap.add_argument("--workers", type=int, default=4, help="parallel videos (default 4)")
    ap.add_argument("--limit", type=int, default=0, help="only process first N videos")
    ap.add_argument("--force", action="store_true", help="reprocess videos already in manifest")
    args = ap.parse_args()

    root = Path(args.corpus).expanduser()
    if not root.is_dir():
        print(f"corpus not found: {root}", file=sys.stderr)
        print("If the Passport drive is attached but unmounted: sudo mount /media/josh/MY_PASSPORT", file=sys.stderr)
        return 2
    if shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None:
        print("ffmpeg/ffprobe not on PATH", file=sys.stderr)
        return 2

    out = Path(args.out)
    (out / "frames").mkdir(parents=True, exist_ok=True)
    manifest = out / "manifest.csv"
    frames_csv = out / "frames.csv"

    scan_root = root / args.subdir if args.subdir and (root / args.subdir).is_dir() else root
    videos = sorted(
        p for p in scan_root.rglob("*")
        if p.is_file() and p.suffix.lower() in VIDEO_EXTS
        and not any(part.startswith((".", "$")) for part in p.relative_to(scan_root).parts)
    )
    done = set() if args.force else load_done(manifest)
    todo = [p for p in videos if p.stem not in done]
    if args.limit:
        todo = todo[: args.limit]

    log(f"corpus: {root}")
    log(f"scanning: {scan_root}")
    log(f"videos: {len(videos)}  already done: {len(done)}  to process: {len(todo)}")

    mode = "w" if args.force or not manifest.exists() else "a"
    frame_mode = "w" if args.force or not frames_csv.exists() else "a"
    all_rows: list[dict] = []
    all_frames: list[dict] = []

    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        futures = {pool.submit(inventory_one, p, root, out, args.frames): p for p in todo}
        for i, fut in enumerate(as_completed(futures), 1):
            path = futures[fut]
            try:
                row, frames = fut.result()
            except Exception as exc:
                row = {k: "" for k in MANIFEST_FIELDS}
                row.update({"vid": path.stem, "path": str(path), "error": str(exc)[:300]})
                frames = []
            all_rows.append(row)
            all_frames.extend(frames)
            status = "ERR" if row.get("error") else f"score={row.get('micrograph_score')}"
            log(f"[{i}/{len(todo)}] {path.name[:60]}  {status}")
            if i % 10 == 0:
                write_csv(manifest, MANIFEST_FIELDS, all_rows, mode)
                write_csv(frames_csv, FRAME_FIELDS, all_frames, frame_mode)
                mode = frame_mode = "a"
                all_rows, all_frames = [], []

    write_csv(manifest, MANIFEST_FIELDS, all_rows, mode)
    write_csv(frames_csv, FRAME_FIELDS, all_frames, frame_mode)
    summarise(manifest, frames_csv, out)
    return 0


def write_csv(path: Path, fields: list[str], rows: list[dict], mode: str) -> None:
    if not rows and mode == "a":
        return
    write_header = mode == "w" or not path.exists()
    with path.open(mode, newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        if write_header:
            w.writeheader()
        w.writerows(rows)


def summarise(manifest: Path, frames_csv: Path, out: Path) -> None:
    rows = list(csv.DictReader(manifest.open(newline="", encoding="utf-8"))) if manifest.exists() else []
    ok = [r for r in rows if not r.get("error")]
    hours = sum(float(r["duration_s"] or 0) for r in ok) / 3600
    strong = [r for r in ok if float(r["micrograph_score"] or 0) >= 0.6]
    weak = [r for r in ok if 0.3 <= float(r["micrograph_score"] or 0) < 0.6]
    low = [r for r in ok if float(r["micrograph_score"] or 0) < 0.3]
    summary = {
        "videos_seen": len(rows),
        "videos_ok": len(ok),
        "videos_error": len(rows) - len(ok),
        "total_hours": round(hours, 3),
        "micrograph_hint_strong": len(strong),
        "micrograph_hint_weak": len(weak),
        "micrograph_hint_low": len(low),
        "hours_in_strong": round(sum(float(r["duration_s"] or 0) for r in strong) / 3600, 3),
        "note": "micrograph_score is a triage heuristic (circular field, low saturation, real texture). It is not a classifier; open the frames before trusting it.",
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    log("")
    log(json.dumps(summary, indent=2))


if __name__ == "__main__":
    sys.exit(main())
