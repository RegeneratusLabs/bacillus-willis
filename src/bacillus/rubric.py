"""Deterministic functional-group assessment.

Turns one observation (per-strip or aggregated) into the assessment object defined by
spec/decision.schema.json. No model, no randomness: the same observation always produces
the same result.

There is no succession-stage output. The product reports functional groups — bacteria,
fungi, protozoa, nematodes, rotifers — and the bacterial/fungal balance.
"""

from __future__ import annotations

from datetime import datetime, timezone

SCHEMA_VERSION = "1.0"

ABUNDANCE = {
    "bacteria": 4, "fungi": 4, "protozoa": 4,
}


def _clamp(x: float, lo: int, hi: int) -> int:
    return max(lo, min(hi, int(round(x))))


def _conf(agreement: dict, fields: list[str], unsure: list[str], default: str = "medium") -> str:
    if any(f in unsure for f in fields):
        return "low"
    vals = [agreement[f] for f in fields if f in agreement]
    if not vals:
        return default
    v = sum(vals) / len(vals)
    if v >= 0.8:
        return "high"
    if v >= 0.5:
        return "medium"
    return "low"


def assess(obs: dict, provenance: dict | None = None) -> dict:
    unsure = list(obs.get("unsure_fields") or [])
    agreement = obs.get("agreement") or {}

    bacterial_score = round(0.6 * (obs.get("bacteria_density", 0) / 4)
                            + 0.4 * (obs.get("bacteria_diversity", 0) / 3), 3)
    fungal_score = round(0.6 * (obs.get("fungi_presence", 0) / 4)
                         + 0.25 * (obs.get("hyphal_robustness", 0) / 2)
                         + 0.15 * (obs.get("fungal_network", 0) / 2), 3)
    delta = fungal_score - bacterial_score
    if delta <= -0.15:
        balance, bconf = "bacterial_leaning", ("high" if delta <= -0.30 else "medium")
    elif delta >= 0.15:
        balance, bconf = "fungal_leaning", ("high" if delta >= 0.30 else "medium")
    else:
        balance, bconf = "balanced", "low" if abs(delta) < 0.07 else "medium"

    types_seen = []
    if obs.get("ciliates_present"):
        types_seen.append("ciliate")
    ptypes = int(obs.get("protozoa_types", 0))
    if ptypes >= 1:
        types_seen.insert(0, "flagellate")
    if ptypes >= 2:
        types_seen.append("amoeba")

    reasons = []
    if obs.get("gate_warning"):
        reasons.append("could not confirm this is microscope imagery")
    if unsure:
        reasons.append("ambiguous: " + ", ".join(unsure[:3]))
    if ptypes <= 1:
        reasons.append("protozoan diversity was low or hard to see")
    if obs.get("fungi_presence", 0) <= 1:
        reasons.append("fungi were absent or seen only as traces")
    if not reasons:
        reasons.append("the group observations were consistent across fields")

    second = []
    if ptypes <= 1:
        second.append("look for ciliates and amoebae")
    if obs.get("fungi_presence", 0) >= 2 and obs.get("fungal_network", 0) == 0:
        second.append("is there a connected hyphal network or only fragments?")
    if obs.get("aggregate_structure", 0) <= 1:
        second.append("is there clean open space between aggregates?")
    if obs.get("bacteria_density", 0) >= 3 and obs.get("bacteria_activity", 0) == 0:
        second.append("is anything moving between frames?")

    level = "high" if (obs.get("gate_warning") or len(unsure) >= 3) else ("medium" if unsure else "low")

    now = datetime.now(timezone.utc).isoformat()
    return {
        "schema_version": SCHEMA_VERSION,
        "groups": {
            "bacteria": {
                "abundance": _clamp(obs.get("bacteria_density", 0), 0, 4),
                "diversity": _clamp(obs.get("bacteria_diversity", 0), 0, 3),
                "activity": _clamp(obs.get("bacteria_activity", 0), 0, 2),
                "confidence": _conf(agreement, ["bacteria_density", "bacteria_diversity"], unsure),
            },
            "fungi": {
                "abundance": _clamp(obs.get("fungi_presence", 0), 0, 4),
                "robustness": _clamp(obs.get("hyphal_robustness", 0), 0, 2),
                "network": _clamp(obs.get("fungal_network", 0), 0, 2),
                "confidence": _conf(agreement, ["fungi_presence"], unsure, default="low"),
            },
            "protozoa": {
                "types": _clamp(ptypes, 0, 4),
                "types_seen": types_seen,
                "activity": _clamp(obs.get("protozoa_activity", 0), 0, 2),
                "confidence": _conf(agreement, ["protozoa_types"], unsure),
            },
            "nematodes": {"present": bool(obs.get("nematodes_present"))},
            "rotifers": {"present": bool(obs.get("rotifers_present"))},
        },
        "balance": {
            "label": balance,
            "confidence": bconf,
            "bacterial_score": bacterial_score,
            "fungal_score": fungal_score,
        },
        "structure": {
            "band": _clamp(obs.get("aggregate_structure", 0), 0, 4),
            "confidence": _conf(agreement, ["aggregate_structure"], unsure),
        },
        "uncertainty": {"level": level, "reasons": reasons[:4], "second_look": second[:3]},
        "references": [],
        "provenance": provenance or {
            "perception_model": "unknown",
            "decision_model": "deterministic-groups",
            "prompt_version": "2026-11-28.1",
            "created_at": now,
        },
    }
