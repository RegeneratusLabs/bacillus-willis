#!/usr/bin/env python3
"""Analyse the merged labels: per-field distributions and blind duplicate agreement.

The duplicate agreement is the barometer's floor: it measures how consistent the
labeller is with itself before any human or ground truth is involved.

Outputs data/labels/analysis.json and prints a table.
"""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path

ORDINAL = ["bacteria_density", "bacteria_diversity", "bacteria_activity",
           "fungi_presence", "hyphal_robustness", "fungal_network",
           "protozoa_types", "protozoa_activity", "aggregate_structure", "clutter"]
BOOL = ["is_micrograph", "overlay", "ciliates_present", "nematodes_present", "rotifers_present"]


def main() -> int:
    rows = json.loads(Path("data/labels/labels.json").read_text())
    primary = [r for r in rows if not r["dup_of"]]
    dup = [r for r in rows if r["dup_of"]]

    # distributions on primary labels
    dist = {}
    for f in ORDINAL:
        c = Counter(r[f] for r in primary)
        modal, n = c.most_common(1)[0]
        dist[f] = {
            "counts": dict(sorted(c.items())),
            "mean": round(sum(r[f] for r in primary) / max(len(primary), 1), 2),
            "modal_share": round(n / max(len(primary), 1), 3),
            "degenerate": (n / max(len(primary), 1)) > 0.85,
        }

    # blind duplicate agreement
    by_id = {r["sample_id"]: r for r in primary}
    agree = {}
    for f in ORDINAL:
        exact = within = n = 0
        for d in dup:
            p = by_id.get(d["dup_of"])
            if not p:
                continue
            n += 1
            diff = abs(d[f] - p[f])
            exact += diff == 0
            within += diff <= 1
        agree[f] = {"n": n,
                    "exact": round(exact / n, 3) if n else None,
                    "within_1": round(within / n, 3) if n else None}
    for f in BOOL:
        n = sum(1 for d in dup if d["dup_of"] in by_id)
        same = sum(1 for d in dup if d["dup_of"] in by_id and d[f] == by_id[d["dup_of"]][f])
        agree[f] = {"n": n, "exact": round(same / n, 3) if n else None}

    micro = [r for r in primary if r["is_micrograph"]]
    micro_agree = [d for d in dup if d["dup_of"] in by_id and by_id[d["dup_of"]]["is_micrograph"] and d["is_micrograph"]]
    micro_agree_stats = {}
    for f in ORDINAL:
        n = len(micro_agree)
        exact = sum(1 for d in micro_agree if d[f] == by_id[d["dup_of"]][f])
        within = sum(1 for d in micro_agree if abs(d[f] - by_id[d["dup_of"]][f]) <= 1)
        micro_agree_stats[f] = {"n": n,
                                "exact": round(exact / n, 3) if n else None,
                                "within_1": round(within / n, 3) if n else None}

    conf = Counter(r["confidence"] for r in primary)
    reasoning = {
        "labels": len(rows),
        "primary": len(primary),
        "duplicates": len(dup),
        "is_micrograph_false": sum(1 for r in primary if not r["is_micrograph"]),
        "overlay_true": sum(1 for r in primary if r["overlay"]),
        "confidence": dict(conf),
        "distributions": dist,
        "micrograph_only": {
            "n": len(micro),
            "share": round(len(micro) / max(len(primary), 1), 3),
            "overlay_share": round(sum(1 for r in micro if r["overlay"]) / max(len(micro), 1), 3),
            "duplicate_pairs": len(micro_agree),
            "duplicate_agreement": micro_agree_stats,
        },
        "duplicate_agreement": agree,
        "mean_unsure_fields": round(sum(len(r["unsure_fields"]) for r in primary) / max(len(primary), 1), 2),
        "most_unsure": Counter(f for r in primary for f in r["unsure_fields"]).most_common(8),
    }
    Path("data/labels/analysis.json").write_text(json.dumps(reasoning, indent=2) + "\n")

    print(f"primary {len(primary)}  duplicates {len(dup)}  non-micrograph {reasoning['is_micrograph_false']}  overlay {reasoning['overlay_true']}")
    print(f"confidence {dict(conf)}  mean unsure fields {reasoning['mean_unsure_fields']}")
    print("\nfield                       mean  modal  self-exact  self-±1  flag")
    for f in ORDINAL:
        a = agree[f]
        print(f"{f:26} {dist[f]['mean']:>5}  {dist[f]['modal_share']:>5}  {a['exact']!s:>9}  {a['within_1']!s:>7}  {'DEGENERATE' if dist[f]['degenerate'] else ''}")
    for f in BOOL:
        print(f"{f:26} {str(agree[f]['exact']):>25}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
