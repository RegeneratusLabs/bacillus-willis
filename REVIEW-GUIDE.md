# Reference check — review guide

**What this is:** the first human check of the model's group labels. It takes 40 minutes for
50 samples, about 2 hours for all 150. Your corrections become the first real ground truth;
everything measured before this is the model agreeing with itself.

## Open it

```
data/review/review.html
```

Open it from your clone's root (e.g. `file:///…/bacillus-willis/data/review/review.html`).
Build it first with `python3 scripts/build_review_ui.py` if the file is not there.

Any browser. No server, no network. Samples are in a fixed random order, so a partial review is
an unbiased sample. The **Hardest first** button re-sorts by model uncertainty if you want to fix
the worst labels instead.

## What to do per sample

1. Look at the three frames (click to zoom). They are the same field, half a second apart.
2. Correct any group band that is wrong.
3. Choose **Correct**, **Wrong labels**, or **Not microscope**.
4. Add a short note if the model missed something obvious.
5. **Save & next** (`S`).

Progress survives a refresh. You can stop and come back; nothing is lost until you clear the
browser's site data.

## The fields, in plain terms

**Bacteria**
- `bacteria_density`: 0 none · 1 sparse (must search) · 2 present · 3 dense haze · 4 dominates
- `bacteria_diversity`: 0 one cell type · 1 a few · 2 several · 3 many (rods, cocci, spirals)
- `bacteria_activity`: 0 none · 1 slight drift/vibration · 2 clear movement

**Fungi**
- `fungi_presence`: 0 none · 1 traces (thin pale strands) · 2 scattered · 3 frequent · 4 dominant
- `hyphal_robustness`: 0 thin/pale only · 1 mixed · 2 thick and/or dark
- `fungal_network`: 0 none · 1 fragments · 2 connected network or long strands

**Protozoa**
- `protozoa_types`: count **types**, not individuals. 0 none · 1 = 1–2 types · 2 = 3–4 ·
  3 = 5–10 · 4 = >10. A flagellate, an amoeba and a ciliate are three types.
- `protozoa_activity`: 0 none · 1 slow/occasional · 2 active between frames

**Structure**
- `aggregate_structure`: 0 loose/cluttered · 1 some stronger aggregates · 2 organised with open
  space · 3 large dark aggregates dominate
- `clutter`: non-living debris load. 0 clean · 1 some · 2 much · 3 obscured

**Other**
- `is_micrograph`: false for a person, title card, diagram, landscape, screenshot
- `overlay`: burned-in text, scale bar, arrows, circles, inset
- `ciliates_present`, `nematodes_present`, `rotifers_present`: true only if you can clearly see one

## Rules of thumb

- **Do not count individuals.** The method judges density, variety and activity, not abundance
  per gram.
- **Do not identify species.** Functional group is the level.
- If a field is genuinely invisible (e.g. no protozoa in any frame), record 0 — that is a real
  finding, not a failure.
- If the three frames are mostly out of focus, mark **Wrong labels** and note "poor focus"; do not
  guess a band.
- If it is a title card or a talking head, press **Not microscope**.

## When you are done

Click **Export corrections**. The browser downloads `human_group_review.jsonl`.

```bash
python3 scripts/import_human_review.py --input ~/Downloads/human_group_review.jsonl
```

That writes `data/labels/human_labels.json` and `data/labels/human_vs_model.json`, and prints
per-field agreement and balance agreement. Those numbers decide whether the model's labels are
good enough to train on, or whether the review band has to grow.

## Suggested first pass

Do **50 samples** in the default random order. That gives an unbiased accuracy estimate. If you
would rather fix the worst labels first, press **Hardest first** — but then the agreement number
is a lower bound, not an estimate.
