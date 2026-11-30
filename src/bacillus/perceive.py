"""Run the local MiniCPM-V observer on an image strip and return validated JSON."""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

PROMPT = (
    "You are a soil microscopy observer. The three images are the same field of view "
    "about half a second apart. Report only what is visible. Never identify species, "
    "never count individuals, never estimate biomass or micrometres, never judge "
    "succession. If this is not a microscope image of soil or compost, set "
    "is_micrograph false. Return the JSON object only."
)


def _extract_json(text: str) -> dict:
    """Pull the first balanced JSON object out of model output."""
    start = text.find("{")
    if start < 0:
        raise ValueError("no JSON object in output")
    depth = 0
    in_str = False
    esc = False
    for i in range(start, len(text)):
        ch = text[i]
        if in_str:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                in_str = False
        else:
            if ch == '"':
                in_str = True
            elif ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    return json.loads(text[start:i + 1])
    raise ValueError("unbalanced JSON in output")


def observe(images: list[str], model: str, mmproj: str, cli: str,
            schema: str, timeout: int = 600) -> dict:
    cmd = [cli, "--jinja", "-m", model, "--mmproj", mmproj,
           "-jf", schema, "-p", PROMPT, "-n", "280", "--temp", "0", "-t", "4"]
    for img in images:
        cmd += ["--image", img]
    cp = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if cp.returncode != 0:
        raise RuntimeError(cp.stderr.strip()[:400])
    return _extract_json(cp.stdout)


def clean_think(text: str) -> str:
    """Remove a reasoning block if the model emits one."""
    return re.sub(r"(?is)<think>.*?</think>", "", text)
