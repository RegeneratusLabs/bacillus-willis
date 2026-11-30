# BACILLUS WILLIS (Mr Willis) — Handover Brief
**Date:** 2026-08-12 · **Author:** Hermes (Josh's co-founder agent)
**Purpose:** State transfer for the coding agent (OpenCode on Victus) taking over Bacillus Willis brainstorming/build from here.

---

## TL;DR — where we landed

- **Architecture LOCKED (revised 2026-08-12):** hybrid — YOLO detector does counting, MiniCPM-V explains. Confirmed by OpenBMB researcher (Aug 2026).
- **NEW constraint decision (this session):** **CPU-only as the baseline, GPU as a bonus.** NOT phone-edge. Target user = microscope users feeding recorded videos into a laptop (researcher/extension realm), PLUS **live recordings** — both must be supported.
- **The product:** watch soil under a microscope (wet-mount 100–400×) and tell the user what's alive — functional groups (bacteria / fungi / protozoa / nematodes), abundance, activity, F:B ratio — in plain language. **Fully offline, open-source.**
- **Key product shift this session:** "confirm findings" + "large-scale counts" = researcher-grade accuracy bar. Numbers are the star (counts + confidence intervals, CSV export); the VLM explanation is the gloss on top.
- **Anti-scope-creep discipline:** v1 stays narrow — 4 functional groups, counts + confidence, plain summary, video in → CSV + summary card out. Resist every "and also..." feature.
- **Lesson from Augury (applied):** probe the risky assumptions BEFORE the big data build. Three probes defined below — all run before committing to the full dataset build.

---

## Architecture (LOCKED — hybrid, researcher-confirmed)

```
microscope → USB/eyepiece camera (or Pixel 6 at eyepiece) — LIVE mode
   OR recorded video file — BATCH mode
    │
    ▼
YOLO11s/seg detector — counts organisms by functional group
    │  frame sampling 1–2 fps / key frames (LIVE); full pass + tracking (BATCH)
    │  [BATCH: multi-object tracking (BoT-SORT/ByteTrack) for proper counts + activity]
    ▼
Summary JSON (counts per group, activity, confidence)
    ▼
MiniCPM-V 4.5 (8B) — explains in plain farmer/researcher language (zero-shot probe FIRST)
    ▼
CSV export + summary card (numbers lead, story follows)
```

### Hardware targets
| Tier | What runs | Notes |
|---|---|---|
| **CPU-only (baseline)** | YOLO11n/s + MiniCPM-V 4.5 Q4 | Small batches fine; explainer ~1–2 tok/s but batch-OK |
| **2GB VRAM (comfortable)** | YOLO11s/m + 8B Q4 with offload | The daily-tool tier |
| **12GB GPU (ideal)** | YOLO11m/seg + 8B full | Large batch throughput. A used 3060 12GB (<$400, known AU market) makes it sing |

**Do NOT over-optimize for CPU purity** — throughput is the feature, not purity. Design for "CPU works, 2GB comfortable, 12GB ideal."

---

## The three risk probes (run BEFORE the big data build — the Augury lesson)

Augury's failure: built the full dataset + trained, then discovered the model couldn't do the task (8% species ID). BW avoids this by probing the risky assumptions for a day each.

| Probe | What | Cost | Decides |
|---|---|---|---|
| **P1 — domain gap / zero-shot explainer** | Take 20 frames from existing `labels/frames/`, run **base MiniCPM-V 4.5 (8B)** zero-shot, ask "what organisms do you see?" | 30 min | Is fine-tuning the explainer viable at all, or is microscope imagery invisible to the vision tower? |
| **P2 — tiny-object counting** | Hand-label **150 frames** (boxes per functional group), train YOLO11s, measure mAP@50 + count accuracy. Gate: counts within ±20% of human on held-out frames | 1 day | Does detection-based counting work on crowded, overlapping, moving microbes? Fallbacks: SAM2 proposals + count, point-based counting |
| **P3 — weak-label quality audit** | 30 clips from `candidate_labels.tsv`, compare narration-derived labels vs human review. Gate: ≥85% agreement | 2 hours | Is the narration-weak-label data clean enough to train on? |

**If P1 fails** → rethink explainer (bigger model, or template-based explanation from YOLO counts — that alone might be enough for v1).
**If P2 fails** → switch counting approach cheaply (segmentation, tracking-based, point-based).

---

## What exists, and where

### The corpus (live, growing — the data engine runs)
| Path | What |
|---|---|
| `/media/josh/MY_PASSPORT/augury-microbe-corpus/` | **THE CORPUS** — 3,531 catalog entries, 258 videos downloaded, 1,715 targets |
| `…/catalog.tsv` | Master catalog (450KB, updated daily 08:35 AEST) |
| `…/videos/` | Downloaded YouTube microscopy videos |
| `…/transcripts/` + `…/subs/` | SRTs / transcripts (narration = weak-label source) |
| `…/labels/candidate_labels.tsv` | **1,312 candidate weak-label clips** (vid, class, start, end, matched, source, dur, n_frames) |
| `…/labels/clips/{bacteria,fungi,nematode,protozoa}/` | Sliced clips per class |
| `…/labels/frames/{bacteria,fungi,nematode,protozoa}/` | Extracted frames per class (P1 probe input!) |
| `…/target_list.tsv` | 1,715 crawl targets |
| `…/DATA_CARD.md` | Corpus documentation |
| Symlink for convenience: `~/hermes-shared/augury-microbe-corpus →` the above (created 2026-08-11) |

### Scripts
| Path | What |
|---|---|
| `~/hermes-shared/research/llm-finetuning/scripts/scrape_corpus.py` | Corpus discovery + pull |
| `~/hermes-shared/research/llm-finetuning/scripts/build_weak_dataset.py` | Narration + subtitle timestamps → weak labels (keyword map: bacteria 1,832 / fungi 1,249 / protozoa 751 / nematode 676 / activity 418 mentions on 20 SRTs) |
| `~/hermes-shared/research/llm-finetuning/scripts/cron_continue_scrape.py` | Daily continuation scrape (cron job `augury-microbe-corpus-daily`, 08:30 AEST, last run OK) |
| `~/hermes-shared/research/llm-finetuning/scripts/pull_stills.py` | Still extraction |

### Docs
| Path | What |
|---|---|
| `~/hermes-shared/projects/bacillus-willis/PROJECT.md` | Project doc (pre-revision — update it with the new constraint decisions) |
| `~/hermes-shared/research/openbmb-augury/notes/02-vision-deepdive.md` | Vision capability deep-dive (what's possible/honest) |
| `~/hermes-shared/research/openbmb-augury/notes/03-deployment-path.md` | OpenBMB deployment path on this hardware |
| `~/hermes-shared/research/openbmb-augury/notes/01-model-catalog.md` | Model catalog |
| Hermes skill `minicpm-finetuning` | Knowledge base — guard rails, LLaMA-Factory playbooks, ModelScope gotchas, MiniCPM model family |

---

## Key decisions & guard rails (non-negotiable)

1. **Hybrid architecture** — YOLO does detection/counting (no MiniCPM detection head exists — researcher confirmed), MiniCPM-V explains.
2. **CPU baseline, GPU bonus.** Not phone-edge. Live + batch both supported.
3. **Functional groups, NOT species ID** — bacteria/fungi/protozoa/nematode (4 classes). Species-level ID is explicitly not the goal.
4. **Numbers lead** — counts + confidence intervals ("42 ± 5"), CSV export. VLM story is the gloss.
5. **Confidence + uncertainty path** — researcher-grade claims need error bounds and an explicit "uncertain" answer. Same honesty principle as Augury's unknown path.
6. **Probe before building** — P1/P2/P3 gates before the full dataset build.
7. **Researcher recipe (from OpenBMB):** downsample_mode=4x · LoRA r 8–16 / α 16–32 · multimodal chat format · include BOTH expert-narration AND simplified farmer language in targets · higher input resolution helps microscope work · LLaMA-Factory or SWIFT.
8. **Fine-tune data plan:** narration weak labels train the VLM explanation layer (image → "there are protozoa…" pairs). YOLO needs BOXES → Grounding-DINO/SAM2 zero-shot proposals + human fix (Colony-Grounded-SAM2 pattern).
9. **Validation:** big-VLM auto-filter (MiMo V2.5 free via OpenCode Go, Qwen-VL for scale) — agreement check ≥85% before scaling; humans review only the uncertain band.
10. **Tier 2 (planned):** 200–500 own-footage clips, hand-labelled — the domain-shock fix + anchor set.
11. **Anti-scope-creep:** v1 = 4 groups, counts + confidence, plain summary, video in → CSV + summary out. Nothing else.
12. **Live mode specifics:** frame sampling 1–2 fps / key frames (NOT continuous video); MiniCPM-V supports ≤128 frames; keep latency + battery sane.

---

## Open questions for the Victus/OpenCode session

1. YOLO11s vs YOLO11-seg for v1 counting — segmentation gives better overlapping-object counts, costs compute. Decide after P2.
2. Tracking (BoT-SORT/ByteTrack) — needed for BATCH proper counts; is per-frame counting acceptable for v1 LIVE? Probably yes (live = approximate, batch = accurate).
3. MiniCPM-V 4.5 (8B) as explainer — download + P1 zero-shot probe. If 8B too heavy for the CPU tier, MiniCPM-V 4.6 (1.3B) LoRA fine-tune is the fallback (the Augury-adjacent path, but on the much-easier 4-class task).
4. Omnimodal (MiniCPM-o 4.5, 9B full-duplex see/hear/speak) — future interface idea ("hold phone to eyepiece, ask what's alive, it narrates live"), NOT v1. Needs ≥12GB GPU; full-duplex fine-tuning not publicly reproducible.
5. CSV/summary output format — define the schema early (it's the contract with the researcher user).

---

## Next actions (in order)

1. Load the `minicpm-finetuning` skill (knowledge base) + read `02-vision-deepdive.md` + `03-deployment-path.md`
2. **Run P1** (30 min, free): 20 frames from `labels/frames/` → base MiniCPM-V 4.5 zero-shot → does it see microbes?
3. **Run P3** (2 hours): 30-clip weak-label audit vs human review → is `candidate_labels.tsv` clean enough?
4. **Run P2** (1 day): label 150 frames → train YOLO11s → mAP@50 + ±20% count gate
5. Report P1/P2/P3 results to Josh → he decides the build path
6. Only after gates pass: full dataset build → YOLO train → explainer fine-tune (if P1 says needed) → CSV/summary pipeline → live + batch modes

**Josh's context:** mid-project on Augury (weed-ID model) — that eval came back 8% species ID and the architecture pivoted to retrieval + formatter (separate handover exists: `~/hermes-shared/projects/AUGURY/handover.md`). He's learned the "probe before building" lesson the hard way and it's non-negotiable now. Plain language, honest numbers, no hype. He's a beginner who's been guided through — keep explanations grounded.
