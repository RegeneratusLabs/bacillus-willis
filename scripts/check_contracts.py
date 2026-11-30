#!/usr/bin/env python3
"""Validate the JSON contracts against their examples.

Run this after touching spec/*.json or the examples. It is deliberately
dependency-light: python3 + jsonschema.

    python3 scripts/check_contracts.py

Exit code 0 = all contracts valid, 1 = failure.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent.parent
CASES = [
    ("spec/observation.schema.json", "spec/examples/observation.example.json"),
    ("spec/decision.schema.json", "spec/examples/decision.example.json"),
    ("spec/reference.schema.json", "spec/examples/reference.example.json"),
]

# Deliberately invalid edits: the validator must reject each one.
NEGATIVE = [
    ("spec/observation.schema.json", "spec/examples/observation.example.json", {"protozoa_types": 9}),
    ("spec/observation.schema.json", "spec/examples/observation.example.json",
     {"image_quality": {"focus": 3, "exposure": 2, "artefacts": ["laser"]}}),
    ("spec/decision.schema.json", "spec/examples/decision.example.json",
     {"balance": {"label": "0.42", "confidence": "medium", "bacterial_score": 0.5, "fungal_score": 0.5}}),
    ("spec/reference.schema.json", "spec/examples/reference.example.json", {"label": {"bin": 7, "labeller": "JS", "labelled_at": "2026-11-27"}}),
    ("spec/reference.schema.json", "spec/examples/reference.example.json", {"split": "holdout"}),
]


def load(rel: str) -> dict:
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def merge(base: dict, patch: dict) -> dict:
    out = json.loads(json.dumps(base))
    out.update(patch)
    return out


def main() -> int:
    failures = 0

    for schema_rel, example_rel in CASES:
        schema, example = load(schema_rel), load(example_rel)
        errors = sorted(Draft202012Validator(schema).iter_errors(example), key=lambda e: list(e.path))
        if errors:
            failures += 1
            print(f"FAIL {example_rel}")
            for e in errors:
                print(f"     {list(e.path)}: {e.message}")
        else:
            print(f"ok   {example_rel}")

    for schema_rel, example_rel, patch in NEGATIVE:
        schema, example = load(schema_rel), load(example_rel)
        errors = list(Draft202012Validator(schema).iter_errors(merge(example, patch)))
        if not errors:
            failures += 1
            print(f"FAIL negative case not rejected: {example_rel} + {patch}")
        else:
            print(f"ok   rejects {patch}")

    print("contracts valid" if failures == 0 else f"{failures} failure(s)")
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
