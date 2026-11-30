"""Render a functional-group assessment as a plain-language report."""

from __future__ import annotations

ABUNDANCE = ["not visible", "sparse", "present", "abundant", "dominant"]
BACT_DIV = ["one cell type", "a few cell types", "several cell types", "many cell types"]
ACTIVITY = ["no movement", "slight movement", "active"]
FUNGI = ["not visible", "traces only", "scattered", "frequent", "dominant"]
ROBUST = ["thin and pale", "mixed", "thick and dark"]
NETWORK = ["no network", "fragments only", "a connected network"]
TYPES = ["none seen", "1–2 types", "3–4 types", "5–10 types", "more than 10 types"]
STRUCT = ["loose and cluttered", "some stronger aggregates", "organised, some open space",
          "large dark aggregates with open space"]
BALANCE = {"bacterial_leaning": "Bacterial-leaning", "balanced": "Balanced",
           "fungal_leaning": "Fungal-leaning"}

FOOTER = ("This compares your sample against a published assessment framework and a library of "
          "reference samples. It is not a laboratory test.")


def summary_lines(d: dict) -> list[str]:
    g, bal, st = d["groups"], d["balance"], d["structure"]
    b, f, p = g["bacteria"], g["fungi"], g["protozoa"]
    lines = [
        f"Bacteria   {ABUNDANCE[b['abundance']]}, {BACT_DIV[b['diversity']]}, {ACTIVITY[b['activity']]}",
        f"Fungi      {FUNGI[f['abundance']]}, {ROBUST[f['robustness']]}, {NETWORK[f['network']]}",
        f"Protozoa   {TYPES[p['types']]}" + (f", {ACTIVITY[p['activity']]}" if p["types"] else ""),
    ]
    animals = [name for name, present in (("nematodes", g["nematodes"]["present"]),
                                          ("rotifers", g["rotifers"]["present"])) if present]
    if animals:
        lines.append(f"Animals    {', '.join(animals)} seen (not counted)")
    lines.append(f"Balance    {BALANCE[bal['label']]}")
    lines.append(f"Structure  {STRUCT[max(0, min(len(STRUCT) - 1, st['band']))]}")
    return lines


def plain_words(d: dict) -> str:
    g, bal = d["groups"], d["balance"]
    b, f, p = g["bacteria"], g["fungi"], g["protozoa"]
    bits = []

    bact = f"bacteria are {ABUNDANCE[b['abundance']]} with {BACT_DIV[b['diversity']]}"
    if b["activity"] == 2:
        bact += " and clearly active"
    elif b["activity"] == 1:
        bact += ", with slight movement"
    bits.append(bact)

    if f["abundance"] == 0:
        bits.append("no fungal hyphae were seen")
    elif f["abundance"] == 1:
        bits.append("fungi appear only as traces")
    else:
        bits.append(f"fungi are {FUNGI[f['abundance']]}, {ROBUST[f['robustness']]}, with {NETWORK[f['network']]}")

    if p["types"] == 0:
        bits.append("no protozoa were found")
    else:
        proto = f"protozoa are present at {TYPES[p['types']]}"
        if p["activity"] == 2:
            proto += " and active"
        elif p["activity"] == 1:
            proto += ", moving slowly"
        bits.append(proto)

    text = "; ".join(bits) + "."
    if bal["label"] == "bacterial_leaning":
        text += " The balance leans bacterial."
    elif bal["label"] == "fungal_leaning":
        text += " The balance leans fungal."
    else:
        text += " Bacteria and fungi are roughly in balance."
    return text[0].upper() + text[1:]


def to_text(d: dict, meta: dict | None = None) -> str:
    meta = meta or {}
    head = f"{meta.get('magnification', 'unknown')} · {meta.get('fields', 'several')} field(s) examined"
    return "\n".join([head, ""] + summary_lines(d) + ["", plain_words(d), "",
                                                       "WHY: " + "; ".join(d["uncertainty"]["reasons"]),
                                                       "", FOOTER]) + "\n"


def to_html(d: dict, meta: dict | None = None) -> str:
    meta = meta or {}
    rows = "".join(
        f"<tr><th>{line.split('  ')[0]}</th><td>{line.split('  ', 1)[1].strip()}</td></tr>"
        for line in summary_lines(d)
    )
    reasons = "".join(f"<li>{r}</li>" for r in d["uncertainty"]["reasons"])
    return f"""<!doctype html><meta charset="utf-8"><title>Bacillus Willis report</title>
<style>
 body{{font:16px/1.55 ui-serif,Georgia,serif;max-width:720px;margin:40px auto;padding:0 20px;color:#1b1b16;background:#fbfaf5}}
 h1{{font-size:22px;margin:0 0 4px}} .sub{{color:#666;font-size:13px;margin-bottom:24px}}
 table{{border-collapse:collapse;width:100%;margin:18px 0}} th{{text-align:left;width:26%;font-weight:600;color:#555;padding:7px 0;border-bottom:1px solid #e3e0d5}}
 td{{padding:7px 0;border-bottom:1px solid #e3e0d5}}
 .box{{background:#f1efe6;padding:14px 16px;border-left:3px solid #9ec46b;margin:18px 0}}
 footer{{margin-top:30px;padding-top:14px;border-top:1px solid #ddd;color:#777;font-size:12px}}
</style>
<h1>Your sample</h1>
<div class="sub">{meta.get('magnification', 'unknown')} · {meta.get('fields', 'several')} field(s) examined</div>
<table>{rows}</table>
<div class="box"><b>In plain words</b><p>{plain_words(d)}</p></div>
<div class="box"><b>Why this answer</b><ul>{reasons}</ul></div>
<footer>{FOOTER}</footer>"""
