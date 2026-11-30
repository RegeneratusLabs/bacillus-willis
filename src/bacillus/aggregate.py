"""Aggregate per-strip observations into one sample-level observation."""

from __future__ import annotations

from statistics import median


def _median_int(xs: list[int]) -> int:
    return int(round(median(xs))) if xs else 0


def aggregate(observations: list[dict]) -> dict | None:
    """Combine strips. Presence uses max/any; density and structure use median.

    Returns None if no strip was judged a micrograph.
    """
    micro = [o for o in observations if o.get("is_micrograph")]
    gate_warning = False
    if not micro:
        # The zero-shot gate is weak on annotated footage. If the observer still saw
        # biological signal, proceed but mark the report as unconfirmed.
        signal = any((o.get("bacteria_density", 0) + o.get("fungi_presence", 0)
                      + o.get("protozoa_types", 0)) > 0 for o in observations)
        if not signal:
            return None
        micro = observations
        gate_warning = True

    def vals(f: str) -> list[int]:
        return [int(o.get(f) or 0) for o in micro]

    def agreement(f: str, value: int) -> float:
        return round(sum(1 for v in vals(f) if abs(v - value) <= 1) / len(micro), 2)

    out = {
        "is_micrograph": not gate_warning,
        "gate_warning": gate_warning,
        "magnification": max((o.get("magnification", "unknown") for o in micro),
                             key=lambda m: sum(1 for o in micro if o.get("magnification") == m)),
        "bacteria_density": _median_int(vals("bacteria_density")),
        "bacteria_diversity": max(vals("bacteria_diversity")),
        "bacteria_activity": max(vals("bacteria_activity")),
        "fungi_presence": max(vals("fungi_presence")),
        "hyphal_robustness": max(vals("hyphal_robustness")),
        "fungal_network": max(vals("fungal_network")),
        "protozoa_types": max(vals("protozoa_types")),
        "protozoa_activity": max(vals("protozoa_activity")),
        "ciliates_present": any(o.get("ciliates_present") for o in micro),
        "nematodes_present": any(o.get("nematodes_present") for o in micro),
        "rotifers_present": any(o.get("rotifers_present") for o in micro),
        "aggregate_structure": _median_int(vals("aggregate_structure")),
        "clutter": _median_int(vals("clutter")),
        "overlay": any(o.get("overlay") for o in micro),
        "strips_total": len(micro),
        "strips_seen": len(observations),
        "agreement": {},
        "unsure_fields": sorted({f for o in micro for f in (o.get("unsure_fields") or [])}),
    }
    for f in ("bacteria_density", "fungi_presence", "protozoa_types", "aggregate_structure", "clutter"):
        out["agreement"][f] = agreement(f, out[f])
    return out
