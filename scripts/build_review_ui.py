#!/usr/bin/env python3
"""Build a standalone, offline human-review page for functional-group labels.

The page embeds the queue and the model's labels. A reviewer corrects any field,
marks the sample correct/wrong/not-microscope, and exports a JSONL file. Progress
is kept in localStorage, so a refresh loses nothing.

There is no succession-stage field. The labels are functional groups: bacteria,
fungi, protozoa, nematodes, rotifers, plus the bacterial/fungal balance.

Inputs:  data/calibration/samples.json, data/labels/labels.json,
         data/labels/decisions.json (optional)
Output:  data/review/review.html
"""

from __future__ import annotations

import json
import random
from pathlib import Path

ORDINAL = {
    "bacteria_density": ["0 none", "1 sparse", "2 present", "3 dense", "4 very dense"],
    "bacteria_diversity": ["0 one type", "1 a few types", "2 several types", "3 many types"],
    "bacteria_activity": ["0 none", "1 slight", "2 active"],
    "fungi_presence": ["0 none", "1 traces", "2 scattered", "3 frequent", "4 dominant"],
    "hyphal_robustness": ["0 thin/pale", "1 mixed", "2 thick/dark"],
    "fungal_network": ["0 none", "1 fragments", "2 network"],
    "protozoa_types": ["0 none", "1 = 1-2 types", "2 = 3-4 types", "3 = 5-10 types", "4 = >10 types"],
    "protozoa_activity": ["0 none", "1 slow", "2 active"],
    "aggregate_structure": ["0 loose", "1 some aggregates", "2 organised", "3 large dark"],
    "clutter": ["0 clean", "1 some debris", "2 much debris", "3 obscured"],
}
BOOLS = ["is_micrograph", "overlay", "ciliates_present", "nematodes_present", "rotifers_present"]
SECTIONS = [
    ("Bacteria", ["bacteria_density", "bacteria_diversity", "bacteria_activity"]),
    ("Fungi", ["fungi_presence", "hyphal_robustness", "fungal_network"]),
    ("Protozoa", ["protozoa_types", "protozoa_activity"]),
    ("Structure", ["aggregate_structure", "clutter"]),
]


def main() -> int:
    samples = {s["sample_id"]: s for s in json.loads(Path("data/calibration/samples.json").read_text())}
    labels = {r["sample_id"]: r for r in json.loads(Path("data/labels/labels.json").read_text()) if not r["dup_of"]}
    decisions = {}
    p = Path("data/labels/decisions.json")
    if p.exists():
        decisions = {d["sample_id"]: d for d in json.loads(p.read_text())}

    queue = []
    for sid, lab in labels.items():
        s = samples.get(sid)
        if not s:
            continue
        d = decisions.get(sid)
        level = d["uncertainty"]["level"] if d else "medium"
        balance = d["balance"]["label"] if d else None
        uncertainty = (2 if level == "high" else 1 if level == "medium" else 0) \
            + min(len(lab.get("unsure_fields") or []), 5) / 3 \
            + (1 if lab.get("overlay") else 0)
        images = [f"../calibration/strips/{sid}/frame_{i}.jpg" for i in (1, 2, 3)]
        if not all((Path("data/review") / x).exists() for x in images):
            images = [f"../calibration/frames/{sid}.jpg"]
        queue.append({
            "sample_id": sid,
            "images": images,
            "labels": {k: lab[k] for k in list(ORDINAL) + BOOLS},
            "notes": lab.get("notes", ""),
            "uncertainty_level": level,
            "balance": balance,
            "unsure": lab.get("unsure_fields") or [],
            "overlay": lab.get("overlay", False),
            "uncertainty": round(uncertainty, 3),
        })
    # random order by default so a partial review is an unbiased sample;
    # the page offers a "hardest first" toggle for targeted fixing.
    random.Random(20261128).shuffle(queue)

    schema = {
        "ordinal": {k: len(v) - 1 for k, v in ORDINAL.items()},
        "options": ORDINAL,
        "bools": BOOLS,
        "sections": SECTIONS,
    }

    html = TEMPLATE.replace("__QUEUE__", json.dumps(queue)).replace("__SCHEMA__", json.dumps(schema))
    out = Path("data/review/review.html")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print(json.dumps({"samples": len(queue), "output": str(out),
                      "first": queue[0]["sample_id"] if queue else None}, indent=2))
    return 0


TEMPLATE = r"""<!doctype html>
<meta charset="utf-8">
<title>Bacillus Willis — group review</title>
<style>
  :root { --bg:#12140f; --panel:#1b1e17; --line:#33382b; --text:#e8e6dc; --dim:#a7a795; --acc:#9ec46b; }
  * { box-sizing: border-box; }
  body { margin:0; background:var(--bg); color:var(--text); font:14px/1.45 ui-sans-serif, system-ui, sans-serif; }
  header { display:flex; align-items:center; gap:18px; padding:12px 18px; border-bottom:1px solid var(--line); position:sticky; top:0; background:var(--bg); z-index:5; }
  header h1 { font-size:15px; margin:0; font-weight:600; }
  .bar { flex:1; height:6px; background:var(--panel); border-radius:3px; overflow:hidden; }
  .bar i { display:block; height:100%; background:var(--acc); width:0; }
  main { display:grid; grid-template-columns: 1.05fr .95fr; gap:18px; padding:18px; }
  .frames { display:grid; grid-template-columns:1fr 1fr 1fr; gap:8px; }
  .frames img { width:100%; border:1px solid var(--line); border-radius:4px; cursor:zoom-in; background:#000; }
  .frames img.zoom { position:fixed; inset:4vh 4vw; width:92vw; height:92vh; object-fit:contain; z-index:20; cursor:zoom-out; }
  .meta { grid-column:1 / -1; display:flex; gap:14px; flex-wrap:wrap; color:var(--dim); font-size:12px; margin-top:2px; }
  .meta b { color:var(--text); font-weight:600; }
  .panel { background:var(--panel); border:1px solid var(--line); border-radius:6px; padding:14px; }
  h2 { font-size:12px; letter-spacing:.09em; text-transform:uppercase; color:var(--acc); margin:16px 0 6px; font-weight:600; }
  h2:first-child { margin-top:0; }
  .row { display:grid; grid-template-columns: 170px 1fr; align-items:center; gap:10px; margin:6px 0; }
  .row label { color:var(--dim); font-size:12px; }
  select, textarea { width:100%; background:#0e100c; color:var(--text); border:1px solid var(--line); border-radius:4px; padding:6px; font:inherit; }
  .checks { display:flex; gap:14px; flex-wrap:wrap; margin:8px 0 2px; }
  .checks label { display:flex; gap:6px; align-items:center; color:var(--dim); font-size:12px; }
  .verdict { display:flex; gap:8px; margin:14px 0 10px; }
  .verdict button { flex:1; padding:8px; border:1px solid var(--line); background:#0e100c; color:var(--text); border-radius:4px; cursor:pointer; }
  .verdict button.sel { border-color:var(--acc); color:var(--acc); }
  .actions { display:flex; gap:8px; margin-top:10px; }
  .actions button { padding:9px 14px; border-radius:4px; border:1px solid var(--line); background:#0e100c; color:var(--text); cursor:pointer; }
  .actions .primary { background:var(--acc); color:#101408; border-color:var(--acc); font-weight:600; }
  .note { color:var(--dim); font-size:12px; margin-top:10px; }
  kbd { background:#0e100c; border:1px solid var(--line); border-bottom-width:2px; border-radius:3px; padding:1px 5px; font-size:11px; }
</style>
<header>
  <h1>Functional-group review</h1>
  <span id="counter" style="color:var(--dim);font-size:12px"></span>
  <div class="bar"><i id="progress"></i></div>
  <button id="sort" style="background:#0e100c;color:var(--text);border:1px solid var(--line);border-radius:4px;padding:6px 10px;cursor:pointer">Hardest first</button>
  <button id="export" style="background:#0e100c;color:var(--text);border:1px solid var(--line);border-radius:4px;padding:6px 10px;cursor:pointer">Export corrections</button>
</header>
<main>
  <div>
    <div class="frames" id="frames"></div>
    <div class="meta" id="meta"></div>
    <div class="note">Click an image to zoom. <kbd>S</kbd> save &amp; next · <kbd>K</kbd> skip · <kbd>E</kbd> export. Corrections are stored in this browser until you export.</div>
  </div>
  <div class="panel">
    <div id="fields"></div>
    <div class="verdict" id="verdict">
      <button data-v="correct">Correct</button>
      <button data-v="wrong">Wrong labels</button>
      <button data-v="not_microscope">Not microscope</button>
    </div>
    <div class="row"><label>Reviewer note</label><textarea id="note" rows="3"></textarea></div>
    <div class="actions">
      <button class="primary" id="save">Save &amp; next</button>
      <button id="skip">Skip</button>
      <button id="prev">Back</button>
    </div>
    <div class="note" id="modelnote"></div>
  </div>
</main>
<script>
const QUEUE = __QUEUE__;
const SCHEMA = __SCHEMA__;
const KEY = "bw_group_review_v1";
let state = JSON.parse(localStorage.getItem(KEY) || "{}");
let i = 0;

function reviewed() { return Object.keys(state).length; }
function render() {
  const q = QUEUE[i];
  if (!q) { document.getElementById("frames").innerHTML = "<p>All done.</p>"; return; }
  document.getElementById("counter").textContent = `${i+1} / ${QUEUE.length} · ${q.sample_id}`;
  document.getElementById("progress").style.width = `${100*reviewed()/QUEUE.length}%`;
  document.getElementById("frames").innerHTML = q.images.map(src => `<img src="${src}" loading="lazy">`).join("");
  document.getElementById("meta").innerHTML =
    `<span><b>balance</b> ${q.balance || "—"}</span>` +
    `<span><b>uncertainty</b> ${q.uncertainty_level}</span>` +
    `<span><b>overlay</b> ${q.overlay ? "yes" : "no"}</span>` +
    `<span><b>unsure</b> ${q.unsure.join(", ") || "—"}</span>`;
  const cur = state[q.sample_id] || {values: {...q.labels}, verdict: "", note: ""};
  let html = "";
  for (const [title, fields] of SCHEMA.sections) {
    html += `<h2>${title}</h2>`;
    for (const field of fields) {
      const opts = SCHEMA.options[field].map((txt, v) =>
        `<option value="${v}" ${cur.values[field] == v ? "selected" : ""}>${txt}</option>`).join("");
      html += `<div class="row"><label>${field}</label><select data-f="${field}">${opts}</select></div>`;
    }
  }
  html += `<h2>Other</h2><div class="checks">` + SCHEMA.bools.map(b =>
    `<label><input type="checkbox" data-b="${b}" ${cur.values[b] ? "checked" : ""}> ${b}</label>`).join("") + `</div>`;
  document.getElementById("fields").innerHTML = html;
  document.getElementById("note").value = cur.note || "";
  document.querySelectorAll("#verdict button").forEach(b => b.classList.toggle("sel", b.dataset.v === cur.verdict));
  document.getElementById("modelnote").textContent = q.notes ? "Model note: " + q.notes : "";
}
function collect() {
  const q = QUEUE[i];
  const values = {...q.labels};
  document.querySelectorAll("[data-f]").forEach(el => values[el.dataset.f] = Number(el.value));
  document.querySelectorAll("[data-b]").forEach(el => values[el.dataset.b] = el.checked);
  const sel = document.querySelector("#verdict button.sel");
  return {sample_id: q.sample_id, values, verdict: sel ? sel.dataset.v : "", note: document.getElementById("note").value, reviewed_at: new Date().toISOString()};
}
function save(next = true) {
  const rec = collect(); state[rec.sample_id] = rec;
  localStorage.setItem(KEY, JSON.stringify(state));
  if (next) { i = Math.min(i + 1, QUEUE.length - 1); render(); }
}
document.getElementById("save").onclick = () => save(true);
document.getElementById("skip").onclick = () => { i = Math.min(i+1, QUEUE.length-1); render(); };
document.getElementById("prev").onclick = () => { i = Math.max(i-1, 0); render(); };
document.querySelectorAll("#verdict button").forEach(b => b.onclick = () => {
  document.querySelectorAll("#verdict button").forEach(x => x.classList.remove("sel"));
  b.classList.add("sel");
});
document.getElementById("frames").onclick = e => { if (e.target.tagName === "IMG") e.target.classList.toggle("zoom"); };
let hardest = false;
document.getElementById("sort").onclick = () => {
  hardest = !hardest;
  if (hardest) QUEUE.sort((a,b) => b.uncertainty - a.uncertainty);
  else QUEUE.sort((a,b) => a.sample_id.localeCompare(b.sample_id));
  i = 0; render();
  document.getElementById("sort").textContent = hardest ? "Alphabetical" : "Hardest first";
};
document.getElementById("export").onclick = () => {
  const lines = Object.values(state).map(r => JSON.stringify(r)).join("\n") + "\n";
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([lines], {type: "application/x-ndjson"}));
  a.download = "human_group_review.jsonl"; a.click();
};
document.addEventListener("keydown", e => {
  if (e.target.matches("textarea, select, input")) return;
  if (e.key === "s") save(true);
  if (e.key === "k") { i = Math.min(i+1, QUEUE.length-1); render(); }
  if (e.key === "e") document.getElementById("export").click();
});
render();
</script>
"""

if __name__ == "__main__":
    raise SystemExit(main())
