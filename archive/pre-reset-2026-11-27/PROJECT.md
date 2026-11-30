# BACILLUS WILLIS — Live Microscope Microbe Analyser

**Purpose:** Watch live soil under a microscope (wet-mount, 100–400×) and tell the farmer what's alive in it — functional groups (bacteria / fungi / protozoa / nematodes), abundance, activity, F:B ratio — in plain language. Fully offline, phone/laptop. Open-source.

**Status (Aug 2026):** Data engine running · Weak-label pipeline built · Architecture locked · Contact with OpenBMB researcher (Discord) for model advice

---

## Architecture (LOCKED — OpenBMB researcher confirmed hybrid, Aug 2026)

```
microscope → USB/eyepiece camera (or Pixel 6 at eyepiece)
    │  live video
    ▼
YOLO11n/s detector — counts organisms by functional group (boxes + counts)
    │  frame sampling 1–2 fps / key frames (NOT continuous video)
    ▼
Summary JSON (counts per group, activity) 
    ▼
MiniCPM-V 4.6 (LoRA fine-tuned) — explains in plain farmer language
```

- **Researcher verdict (OpenBMB):** use YOLO for precise counting of small moving organisms; MiniCPM-V for the language side. No specialized detection head exists in the MiniCPM family. Single-VLM counting of many tiny objects under phone constraints = not recommended.
- **Video input:** MiniCPM-V 4.6 supports video (≤128 frames) but researcher recommends frame sampling (1–2 fps / key frames) over continuous high-FPS — keeps latency + battery sane.
- **Fine-tune recipe (researcher):** downsample_mode=4x ✓ · LoRA rank 8–16, alpha 16–32 · standard multimodal chat format (image + prompt → description/count/explanation) · **include BOTH expert-narration style AND simplified farmer language in targets** · higher input resolution helps microscope work · LLaMA-Factory + SWIFT both fully support 4.6.
- **Implication for data:** narration weak labels train the VLM explanation layer naturally (image → "there are protozoa…" pairs). For YOLO we need BOXES → Grounding-DINO/SAM2 zero-shot proposals + human fix (the Colony-Grounded-SAM2 pattern).
- Species-level bacteria ID is **not** the goal — functional groups + activity is the product.
- Everything on-device: Victus 6GB, Pixel 6 (sampled frames), ASUS mini-PC (shed server).

## The data engine (running)

- **Corpus:** `/media/josh/MY_PASSPORT/augury-microbe-corpus/` — 241 YouTube videos (24GB) of narrated soil microscopy + SRTs + transcripts. Daily cron (`augury-microbe-corpus-daily`, 08:30 AEST) keeps discovering + pulling (1,172 targets, ~400/day cap). Telegram morning summary.
- **Weak labels:** expert narration + subtitle timestamps = labels. `build_weak_dataset.py` → keyword map (bacteria/fungi/protozoa/nematode + activity) → sliced clips + frames → `candidate_labels.tsv`.
- **Keyword map validated** on 20 SRTs: bacteria 1,832 / fungi 1,249 / protozoa 751 / nematode 676 / activity 418 mentions. Nematode is the thin class — targeted queries in the daily crawl.
- **Tier 2 (planned):** 200–500 own-footage clips, hand-labelled — the domain-shock fix + anchor set.
- **Validation (planned):** big-VLM auto-filter (MiMo V2.5 free via OpenCode Go, Qwen-VL for scale) — agreement check ≥85% before scaling; humans review only the uncertain band.

## Links

- Vision deep-dive research (what's possible/honest): `~/hermes-shared/research/openbmb-augury/notes/02-vision-deepdive.md`
- OpenBMB deployment path (MiniCPM-V on this hardware): `~/hermes-shared/research/openbmb-augury/notes/03-deployment-path.md`
- Corpus scripts: `~/hermes-shared/research/llm-finetuning/scripts/` (scrape_corpus.py, build_weak_dataset.py, cron_continue_scrape.py)

## Resolved — OpenBMB researcher answers (Aug 2026)

1. **Single VLM vs hybrid?** → Hybrid: YOLO for detection/counting, MiniCPM-V for explanation. No MiniCPM detection head exists.
2. **Frames vs video clips?** → MiniCPM-V 4.6 supports ≤128 frames; sample 1–2 fps / key frames on-device.
3. **Fine-tune tips?** → downsample_mode=4x, LoRA r 8–16 / α 16–32, multimodal chat format, dual-style targets (expert + farmer), higher input resolution, LLaMA-Factory or SWIFT.
4. **MiniCPM detection model?** → None exists — stay with YOLO.

## Next steps

1. Researcher answers → lock model design
2. Build weak dataset (run build_weak_dataset.py on corpus batch 1)
3. Big-VLM validation + review pass
4. Train YOLO detector → Tier-2 own footage → MiniCPM-V explainer fine-tune (LLaMA-Factory, guard rails from Augury vision plan)
