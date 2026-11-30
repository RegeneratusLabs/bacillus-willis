# Reference library — build spec

This is the critical path. Everything else in the plan can run in parallel; nothing can
replace this. Without it there is no group label, no comparison feature, and no honest
evaluation.

A reference clip is a **standardised capture of one field of view** (see
[`capture-protocol.md`](capture-protocol.md)). It is not a still, not a highlight reel, and not
something lifted from YouTube.

---

## 1. How many, and what mix

| Target | Count | Notes |
|---|---|---|
| Samples | **150** | one soil sample = one slide = 1–3 clips |
| Clips | **~300** | keep the best 2 fields per sample |
| Minimum viable pilot | **60 samples / 60 clips** | enough to test the method, not enough for G2 |
| Contexts | 5 × ~30 samples | tilled annual, pasture, orchard, forest, compost |
| Held-out test | 15% of samples (~23) | frozen before any model work; κ reported with its CI |

**Do not pre-select by appearance.** Pick soils by *management context* — what the farmer did
to the land — and let the sorting produce the spectrum. If you only collect healthy pasture,
the spectrum collapses to one end.

**Compost is not optional.** It is the cheapest source of strongly fungal and strongly bacterial
material, and it anchors both ends of the spectrum.

## 2. How labels are produced: anchor-based binning

Humans are unreliable at absolute scoring ("rate this 1–5") and reliable at comparison ("which
of these two is more fungal?"). So the library is built by **sorting against six anchors**, not
by rating.

### Step 1 — choose the anchors

Six clips, one per bin:

| Bin | What it is | Typical source |
|---|---|---|
| 1 | strongly bacterial, little fungal | long-tilled annual ground |
| 2 | bacterial with traces | weedy annual |
| 3 | bacterial-leaning, fungi visible | improved pasture |
| 4 | approaching balance | diverse pasture / garden |
| 5 | fungal-leaning | orchard floor, mulch |
| 6 | strongly fungal | forest litter, mature compost |

The anchors are chosen by the expert (or by consensus of two labellers) and are **never changed
after v1 is frozen**. Every later clip is placed relative to them.

### Step 2 — place each clip

The labeller watches the clip once at normal speed, then compared with the six anchor stills,
assigns **one bin**. About 45 seconds per clip. No scoring, no counting, no free text.

- Labeller sees the clip and the anchors, not the farmer's context, so expectation cannot bias
  the placement.
- If a clip sits between two bins, pick the lower one and mark confidence `low`.
- If a clip is unusable (blurred, wrong magnification, not microscope imagery), reject it — do
  not bin it.

### Step 3 — name the bands

A practitioner reviews ~20 clips across the range and labels the **groups** in each: bacteria
band, fungal band, protozoa types, structure. The bins themselves are named by balance —
bins 1–2 = **bacterial-dominant**, 3–4 = **mixed**, 5–6 = **fungal-dominant**. That naming is
descriptive, not a succession stage.

If no practitioner is available, the bins still work for comparison and retrieval; the balance
names are then marked "provisional" in the product.

### Step 4 — measure agreement

A second labeller bins 40 clips (stratified across the range). Compute **quadratic-weighted
κ**:

- κ ≥ 0.7 → keep six bins.
- 0.6 ≤ κ < 0.7 → keep six bins, report the ceiling.
- κ < 0.6 → collapse to three bins (bacterial-dominant / mixed / fungal-dominant) and
  re-measure. If it is still below 0.6, the product ships comparison-only, without balance
  names.

This is the human ceiling. It must be recorded in the evaluation report before any model result.

## 3. Quality gates for acceptance

A clip enters the library only if:

- magnification is 400× (or explicitly 100× and tagged);
- **≥ 8 seconds usable** footage;
- focus ≥ 2 and exposure ≥ 2 on the 0–3 scale;
- no talking head, title card, overlay text or digital zoom;
- not a duplicate (sha256 match, or perceptual hash Hamming distance ≤ 5);
- consent and licence fields are complete (see §5).

Rejects are logged with a reason, not silently dropped.

## 4. Splits and leakage

- Split by **sample_id**, never by clip: two clips from one slide are not independent.
- 70% train / 15% validation / 15% test.
- Stratify by context and by bin, so no bin is missing from the test set.
- The test split is frozen when v1 is frozen. No prompt, threshold or weight is tuned on it.
- Any clip added after the freeze goes to `train` only, and the version becomes v2.

## 5. Consent, licence, privacy

- Written permission per contributor, recorded in `consent.scope` in plain words.
- Clips contain microscope fields, not people. If a clip accidentally contains a face, voice or
  identifying detail, it is rejected.
- Store region only ("Northern Rivers"), never farm name or address.
- Deletion on request: `clip_id` goes on a removal list; the file and embeddings are deleted and
  the model is not retrained on it until the next version.
- **Do not use Mikroliv's photographs** — their guide is licensed for non-commercial use and
  says to credit the source. Follow their rubric; build our own images. If we want their images,
  ask them first; they are an ecological farming association and likely cooperative.
- Public CC BY imagery may be added only with the licence recorded and attribution preserved.

## 6. Storage layout

```
data/references/
  index.csv                 one row per clip, mirrors the JSON
  anchors/                  six anchor stills + anchor.json
  ref_0001/
    clip.mp4
    meta.json               validates against spec/reference.schema.json
    frames/                 six sampled stills (for UI thumbnails)
    embedding.npy           added in Phase 4
```

`meta.json` is the source of truth; `index.csv` is a derived convenience and is rebuilt from the
JSON files.

## 7. What "done" looks like

- 150 samples / ~300 clips, across five contexts.
- Every clip has a bin, a confidence and complete consent/licence.
- 20 clips carry group labels; the balance cut is recorded.
- Weighted κ measured on 40 clips and written down.
- Splits frozen; test set untouched.
- The schema validates for every `meta.json`.

## 8. Time and cost

| Step | Who | Time |
|---|---|---|
| Capture 150 samples | Josh + 5–10 farmers | 40–50 h spread over 2–3 weeks |
| Bin 300 clips | Josh (or a helper) | ~4 h |
| Second labeller, 40 clips | second person | ~1 h |
| Group labelling (20 clips) | practitioner | ~2 h |
| Ingestion + validation | agent | automated |

The binding constraint is recruiting contributors, not compute. If 5–10 farmers cannot be
found, start with 60 clips from one scope and treat it as a **pilot**: enough to test the
pipeline, not enough to claim a group assessment.

## 9. Failure modes to watch

- **All clips from one scope.** The model learns that scope's lighting, not soil biology.
- **All clips from one season.** The library becomes a season detector.
- **Anchors chosen after the fact.** That is fitting the labels to the model; anchors must be
  fixed first.
- **Bins assigned by the same person who will evaluate the model.** Keep the second labeller
  independent.
- **Silent rejects.** Every rejected clip is logged; a high reject rate means the capture
  protocol is not being followed.
