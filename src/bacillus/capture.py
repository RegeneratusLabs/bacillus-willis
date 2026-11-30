"""Turn a microscope video into observation strips."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path


def _run(cmd: list[str], timeout: int = 120) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)


def probe_duration(video: Path) -> float:
    cp = _run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
               "-of", "json", str(video)], timeout=60)
    if cp.returncode != 0:
        raise RuntimeError(cp.stderr.strip()[:200])
    return float(json.loads(cp.stdout)["format"]["duration"])


def extract_strips(video: Path, outdir: Path, count: int = 4, width: int = 1024,
                   duration: float | None = None) -> list[dict]:
    """Extract `count` strips, each three frames 0.5 s apart, spread over the video.

    Starts at 5% and ends at 95% so fades and end cards are skipped.
    """
    video = Path(video)
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    duration = duration or probe_duration(video)
    start, end = duration * 0.05, duration * 0.95
    span = max(end - start, 1.0)
    step = span / max(count, 1)

    strips = []
    for i in range(count):
        t = start + i * step
        sid = f"strip_{i + 1:02d}"
        paths = []
        for k, dt in enumerate((0.0, 0.5, 1.0), 1):
            out = outdir / f"{sid}_f{k}.jpg"
            cp = _run(["ffmpeg", "-v", "error", "-nostdin", "-y",
                       "-ss", f"{t + dt:.3f}", "-i", str(video),
                       "-frames:v", "1", "-vf", f"scale={width}:-2", "-q:v", "3", str(out)],
                      timeout=90)
            if cp.returncode == 0 and out.exists() and out.stat().st_size:
                paths.append(str(out))
        if len(paths) == 3:
            strips.append({"strip_id": sid, "t_s": round(t, 2), "images": paths})
    return strips
