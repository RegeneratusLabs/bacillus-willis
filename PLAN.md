# BACILLUS WILLIS — Build Plan v1

**Date:** 2026-11-27 · **Revised:** 2026-11-28 · **Status:** signed off; build in progress
**Revision 2026-11-28:** the succession-stage output (pioneer / middle / climax) is removed. The
product reports functional groups — bacteria, fungi, protozoa, nematodes, rotifers — and the
bacterial/fungal balance. See §0 D7.
**Supersedes:** everything in `archive/pre-reset-2026-11-27/`
**One-line:** a farmer records their own soil under a microscope; the app tells them, in plain
language, what is dominant, what is missing, and how their sample compares to a reference
library — honestly, offline, on a laptop.

---

## 0. Decisions already made (by Josh, this session)

| # | Decision |
|---|---|
| 1 | The product is **soil-food-web based**, not a generic microbe detector. |
| 2 | It reports **what is abundant / present / missing** — large numbers of fungi, bacteria, protozoa — not precise counts. |
| 3 | The stack is **OpenBMB / MiniCPM top to bottom**. |
| 4 | The stack needs a **decision model**. The layer is model-agnostic behind a JSON schema; MiniCPM5-2B is the default, not a requirement. |
| 5 | Training happens on **rented GPUs**; the shipping target is an **OptiPlex-class CPU** (i5, 16 GB, no GPU). |
| 6 | **Human-in-the-loop review** is available for collected imagery. |
| 7 | **DeepSeek V4.1 Flash** is available to auto-profile the bulk of imagery. |
| 8 | Old plans and docs are **discarded**. |
| 9 | **Corpus-trained weights are approved** — research project, no price target, transparent provenance. |

---

## 1. What the product is

**User:** a farmer, grower or amateur who owns a compound microscope and practises the
Soil Food Web / Mikroliv "crude" method. They already look at their soil. They want a second
opinion, not a laboratory certificate.

**Input:** a short video (or set of stills) shot down the eyepiece at 400×, of a wet mount
prepared the standard way (soil + water, settled, one drop under a coverslip).

**Output:** a one-page report, in plain language:

```
YOUR SAMPLE — 28 November
──────────────────────────────────────────────
400× · 500 µm field · 6 fields examined · 12 s clip
Bacteria   abundant, several cell types, active
Fungi      traces only, thin and pale, fragments only
Protozoa   3–4 types, active
Animals    nematodes seen (not counted)
Balance    Bacterial-leaning
Structure  some stronger aggregates

IN PLAIN WORDS
Bacteria are abundant and active, with several cell types. Fungi appear
only as traces, with no network. Protozoa are present at 3–4 types and
moving. The balance leans bacterial.

WHAT WOULD MOVE IT FORWARD
Less disturbance, living roots, mulch. Expect fungi first, structure later.

CONFIDENCE  Medium — fungi were seen in only 3 of 6 fields.
PRECISION   Moderate. One slide, one moment. Not a substitute for
            sampling across the paddock, or across seasons.
COMPARE     [ref sample]  [ref sample]
──────────────────────────────────────────────
This compares your sample against a published assessment framework and a
library of reference samples. It is not a laboratory test.
```

### Non-goals (v1)

- No species identification. Not at any level.
- No bacteria counts, no per-gram numbers, no biomass in µg/g.
- No hyphal length measurement.
- No numeric F:B ratio — a **band** only (bacterial-leaning / balanced / fungal-leaning).
- No nematode enumeration. Observed and noted, never counted.
- No claim of equivalence to a commercial Soil Food Web lab test (those use epifluorescence,
  MPN dilution and Baermann extraction; we automate the brightfield wet mount).
- No cloud dependency at runtime.
- No succession-stage label (pioneer / middle / climax). The report names groups and bands.

### Prior art, so we are not guessing

- A USDA-NRCS-funded UTSA proof of concept does video → frames → CNN → **fungal biomass
  only**, at 100×/400×. It validates the ingestion path; it does not do the multi-group,
  plain-language report.
- Commercial labs (Spring Hill, SFI Australia, Earthfort) sell lab tests at $95–150/sample and
  courses at £273–A$2,200. None ships an offline image-based app.
- No public dataset carries the label we need (§4.1). The taxonomy is ours.

---

## 2. The rubric we are encoding

Source: Mikroliv / Økologisk Landsforening, *Do-It-Yourself Guide for Microscopy of
Agricultural Soil* (2020), Part 3, plus the Soil Food Web qualitative assay it descends from.
Kept in `research/mikroliv.txt` (full text) and `research/mikroliv.pdf`.

The guide describes five characteristics along a gradient. We use those descriptions to define
what to observe; we do **not** output the stage. The columns below are the guide's own wording,
relabelled as low / intermediate / high so the stage names do not leak into the product.

| Characteristic | Low | Intermediate | High |
|---|---|---|---|
| **Bacteria** | dense, few cell types, little movement | in balance with fungi | less dense, more types, may be more active |
| **Fungi** | very few; thin pale/clear fragments | more noticeable; larger, more robust, more numerous, often darker | clearly dominant; large robust networks, various colours and sizes |
| **Structure** | loose material, cluttered, few/no aggregates, non-living material pale | cleaner, more organised, stronger darker aggregates, some open space | large dark aggregates, plenty of clean open space |
| **Protozoa** | few; mostly small flagellates, low diversity (1–4 types) | easier to find, larger, more active, better diversity (5–10 types) | easy to find, active, highly diverse |
| **Overall biodiversity** | low — must search for signs of life | moderate — easy to see signs of life | high — many obvious signs of life |

Two facts from the source that shape the product:

1. The guide **never asks the user to count bacteria**. It assesses density and variety of cell
   types. Protozoa are counted in *types*, not individuals. The method is a coarse visual
   classification, and our software should be no more precise than the method.
2. The guide says of the middle of the range, verbatim: *"It will likely take some experience
   before you can recognize this."* The tool must therefore report **bands with confidence**,
   never a verdict.

The commercial qualitative assay adds two things we borrow:

- **A four-band vocabulary** — *excellent / good / adequate / poor* — used by the Soil Foodweb
  Institute for a visual scan. Our ordinal 0–4 observation scale maps onto it, so the model's
  output already speaks the language practitioners were taught.
- **A plant-suitability sentence** tied to the fungal/bacterial balance (weedy annuals →
  vegetables → pasture → orchard → forest). We express balance as a **band with a "suited to"
  sentence**, never a ratio.

Two visual criteria worth encoding because practitioners use them:

- **Hyphal diameter.** SFW treats hyphae wider than ~3 µm as "beneficial fungi" — explicitly
  noting this is *not proven as scientific fact*. We can score relative thickness without a
  scale; with a one-time stage-micrometer calibration (a cheap slide) we could score µm.
- **Ciliates as an oxygen indicator.** A high ciliate population may indicate anaerobic
  conditions; flagellates and amoebae are aerobes. This turns a presence flag into advice.

### 2.1 How precise can this honestly be?

The commercial test we are *not* reproducing is itself poorly reproducible. From the only
side-by-side study found (two SFW consultants + PLFA on the same samples):

| Measure | Lab 1 | Lab 2 | PLFA |
|---|---|---|---|
| Bacteria | 1,434 µg/g | 528 µg/g | — |
| Fungi | 35 µg/g (SD ±45) | 110 µg/g (SD ±86) | — |
| F:B | 0.024 | 0.21 | 1.0 |

Same field resampled a week later: 1,002 µg/g bacteria, 7 µg/g fungi. Across 192 studies,
microscopy-derived F:B spans 0.106–9.08 depending on method. The Danish reviewers' conclusion
was that SFW analyses show "very high uncertainty and large differences between providers" and
that no tested method should be used as direct decision support.

**This does not kill the product; it defines it.** We are not measuring biomass. We are giving a
farmer a consistent, explainable second opinion against a published visual rubric and a reference
library. Every number we refuse to print is a number the method cannot support. The report's
honesty footer is therefore load-bearing, not decoration.

### 2.2 What a report must contain to be trusted

Derived from what practitioners and commercial labs actually print. Every one of these is a
field in the report, not a nicety:

1. **Magnification, field-of-view width, and how many fields were examined.** Without these,
   nothing in the report is interpretable.
2. **Prep metadata** — sample depth, composite vs core, soil:water ratio, rest time. Comparison
   across seasons is meaningless if these drift.
3. **Functional groups, not species.**
4. **A reference point** — the group bands and the nearest reference samples.
5. **A precision statement.** "Too few organisms; precision low" is a legitimate, trust-building
   output. Commercial reports treat it as a headline, not a footnote.
6. **One-line verdict + one plain action.**
7. **Explicit limitations** — one slide, one moment, sampling dominates.

### 2.3 Capture assumptions the software must survive

- **Thin depth of field.** Operators rock focus constantly; expect half-focused frames and
  focus breathing. The unit of input is a **sequence**, never a single still.
- **Motion is the primary cue.** Flagellates twitch, ciliates glide, amoebae ooze; often the
  *particles* move before the organism is recognisable.
- **Scale is unknown unless stated.** Every rubric cue is relative ("thin vs robust hyphae",
  "1–4 vs 5–10 types"). The app must ask for magnification and refuse to guess silently.
- **Colour drift** from auto-exposure and phone cameras. Normalise before any colour-based call.
- **Debris, bubbles, mineral grains, root hairs** are normal and must be modelled as
  "clutter", not treated as organisms.
- **Resolution floor.** A 1 µm bacterium is at the edge of 400× brightfield. The product must
  not pretend otherwise.
- **Burned-in overlays are common in the corpus.** Tutorial videos carry arrows, circles and
  captions ("Mineral Dust", "Bacteria (tiny white dots)"). A model trained on them learns to read
  labels instead of looking at organisms. The ingest gate must flag overlays, and training frames
  with them are excluded or masked. The inventory heuristic cannot see them — it scored an
  annotated frame 1.0 — so this is a human/VLM triage job.

---

## 3. Architecture

Four layers. Perception observes, decision judges, report speaks. Nothing skips a layer.

```
 video / stills
      │
      ▼
 ┌──────────────────────────────────────────────────────────────┐
 │ 1. INGEST + QUALITY GATE                                     │
 │    magnification ask · colour normalise · 3-frame strips     │
 │    blur/exposure check · duplicate drop                      │
 │    "is this microscope footage?" (MiniCPM-V binary)          │
 └──────────────────────────────────────────────────────────────┘
      │  N good strips + motion energy
      ▼
 ┌──────────────────────────────────────────────────────────────┐
 │ 2. PERCEPTION — MiniCPM-V 4.7                                │
 │    per-strip structured observations (JSON, ordinal scores)  │
 │    shipped: 1B (LoRA)   teacher: 35B-A3B (rented GPU)        │
 └──────────────────────────────────────────────────────────────┘
      │  observation distributions across strips
      ▼
 ┌──────────────────────────────────────────────────────────────┐
 │ 3. DECISION — MiniCPM5-2B, fine-tuned for the rubric        │
 │    deterministic rubric score + reference-library position   │
 │    → group bands, balance, confidence                        │
 │    emits targeted "second look" questions if uncertain       │
 └──────────────────────────────────────────────────────────────┘
      │  decision JSON (typed, auditable)
      ▼
 ┌──────────────────────────────────────────────────────────────┐
 │ 4. REPORT — MiniCPM5-2B (v1) / AgentCPM-Report               │
 │    template slots + model prose, constrained to the JSON     │
 │    → HTML/PDF report + JSON export                           │
 └──────────────────────────────────────────────────────────────┘
```

### 3.1 Why this order

- **Observe, then judge, then speak.** The model never invents a group band directly from pixels.
  Every conclusion traces back to named observations, which is what makes the report auditable
  and the errors debuggable.
- **The decision layer is deterministic first.** A rubric scorer turns observations into
  group bands and a balance. The model only adjudicates ambiguity and writes the reasoning. That means a
  bad decision can be traced to a threshold, not to a mood.
- **The report cannot invent numbers.** It receives a JSON with fixed fields and a rule that
  every sentence must be supported by a field. Faithfulness is tested, not assumed.

### 3.2 The models

| Layer | Model | Size | Why |
|---|---|---|---|
| Perception (shipped) | **MiniCPM-V 4.7-1B** | 1.55B | current V line; dense `4x` token mode for detail; 0.67 GB Q4 + 1.11 GB mmproj; CPU-viable |
| Perception (teacher) | **MiniCPM-V 4.7-35B-A3B** | 35B total / 3B active | same family, same tokeniser; strong enough to generate high-quality observation labels on rented GPU |
| Decision (default) | **MiniCPM5-2B** | 2.52B | adjudicator; shares weights with the report model; 1.56 GB Q4; CPU-viable. Swappable. |
| Report (v1) | **MiniCPM5-2B** | 2.52B | same weights, different prompt; keeps one model in RAM |
| Report (quality tier) | **AgentCPM-Report** | 8.18B (on MiniCPM4.1-8B) | purpose-built report generator, Apache-2.0, GGUF |
| Reference retrieval | **VisRAG-Ret** | 3.43B (on MiniCPM-V 2.6) | embeds images directly, no OCR; nearest-neighbour reference library |

All Apache-2.0. All OpenBMB. No Qwen/Llama model in the shipped path.

**Toolchain:** `ms-swift` is the primary fine-tuning path — MiniCPM-V 4.7 is **not** supported
by LLaMA-Factory. Requires `transformers>=5.18.0`. `--packing false --padding_free false` are
mandatory. `downsample_mode` must be passed to *both* `apply_chat_template` and `generate`, and
`max_slice_nums` should be 36 for images / 1 for video. These are the known silent-failure
points.

### 3.3 The decision layer — a schema, not a model

The decision layer's contract is [`spec/decision.schema.json`](spec/decision.schema.json). What
sits behind it is replaceable. That is deliberate: the best model for judging ordinal evidence
is probably not the best model for writing a report, and neither is fixed yet.

It does not classify a succession stage. It assigns functional-group bands and a balance. Three
parts, run in order:

1. **Deterministic scorer** — the guide's rubric, weighted. No training, always runs, fully
   explainable. If it and everything else fail, this still produces a defensible answer.
2. **Learned scorer** — ordinal logistic regression or gradient boosting over the 11 observation
   fields plus reference-library distance. Kilobytes, CPU, calibrated, interpretable. Trained on
   the 150 reference samples. This is the statistical backbone.
3. **Adjudicator** — a small language model that sees only the cases where (1) and (2) disagree
   or confidence is low. It returns the final decision plus the reasons. **Default:
   MiniCPM5-2B**, because the same weights also write the report — the CPU app loads one 2B
   model instead of two.

The adjudicator is swappable. Jev, a non-MiniCPM model, or a larger MiniCPM can take that slot
without touching the pipeline, because the interface is JSON in, JSON out. Nothing else depends
on which model is there.

**Why the LLM is not the decision-maker.** The decision is mostly arithmetic over ordinal
observations. A calibrated linear model does that better, cheaper and more predictably than a
generative model. The LLM's job is judgement on ambiguity and explanation — the part arithmetic
cannot do.

Jev remains a legitimate option for the adjudicator slot: it answers typed rubric questions with
probabilities, costs ~$0.042 per million input tokens, and its output shape is close to ours.
But it is cloud-only and its image path is officially "Dreamer-ready", so it is not the default
and nothing depends on it.

### 3.4 The second-look loop

If a group's band is low-confidence, or a characteristic is missing, it emits up to three
targeted questions ("look for ciliates", "is there a dark hyphal network?", "how much
open space between aggregates?"). The perception model re-reads a capped subset of strips with
those questions. One extra pass, never a loop.

This is the "feeding back into the vision model" that Josh sketched — bounded, testable, and
cheap.

### 3.5 The decision object

Everything downstream reads this, and nothing else:

```json
{
  "schema_version": "1.0",
  "groups": {
    "bacteria": {"abundance": 3, "diversity": 1, "activity": 1, "confidence": "medium"},
    "fungi":    {"abundance": 2, "robustness": 1, "network": 0, "confidence": "low"},
    "protozoa": {"types": 2, "types_seen": ["flagellate", "amoeba"], "activity": 2, "confidence": "medium"},
    "nematodes": {"present": true},
    "rotifers": {"present": false}
  },
  "balance": {"label": "bacterial_leaning", "confidence": "medium",
              "bacterial_score": 0.58, "fungal_score": 0.425},
  "structure": {"band": 1, "confidence": "medium"},
  "uncertainty": {
    "level": "medium",
    "reasons": ["protozoan diversity seen in only 2 of 6 fields"],
    "second_look": ["look for ciliates", "is there a dark hyphal network?"]
  },
  "references": [{"clip_id": "ref_042", "distance": 0.12}, {"clip_id": "ref_017", "distance": 0.19}],
  "provenance": {"perception_model": "MiniCPM-V-4.7-1B", "decision_model": "deterministic-groups",
                 "prompt_version": "2026-11-28.1", "created_at": "2026-11-28T07:40:00+10:00"}
}
```

Confidence is agreement across fields, not a softmax: a group seen consistently across six fields
is `high`; a group seen in two is `low`. No probability is reported that a single stream can fake.

Probabilities are calibrated before shipping: temperature scaling fitted on the golden set, ECE
reported. A confidence label without calibration is decoration.

### 3.6 How the assessment is actually computed

1. **Per-field bands.** Each observation field (bacteria density, fungal presence, protozoa
   types, structure) is aggregated across strips: presence and diversity use the maximum,
   density and structure use the median, activity uses the maximum. The aggregate carries an
   agreement score per field.
2. **Group bands.** The aggregate maps directly to the group object. Confidence per group comes
   from agreement and from whether the field was marked unsure.
3. **Balance.** A visual score: bacteria from density and diversity; fungi from presence,
   robustness and network. The difference gives bacterial-leaning, balanced or fungal-leaning.
   This is a band, never a biomass ratio.
4. **Reference position.** Once the library exists, the nearest clips are attached as comparison,
   never as a second vote that can override the observations.
5. **Adjudication.** Only when a group band is low-confidence does the small model re-read the
   strips with a targeted question. It cannot invent a group the observations did not support.

---

## 4. Data plan

Three sources, three different jobs. Confusing them is what killed the previous plan.

| Source | What it is good for | What it cannot do |
|---|---|---|
| **A. YouTube corpus** (367 videos, 28 GB, on the Passport drive) | teaching the model what organisms *look like*; protozoa/fungi/nematode morphology; domain variety | **group bands from survey fields** — edited footage, changing magnification, no standard prep, talking heads |
| **B. CC BY reference datasets** | organism recognition; a clean licensing path | soil-food-web context; brightfield wet-mount comparison |
| **C. Our own standardised captures** (reference library) | **group bands and balance** — the only source that can carry them | scale (needs farmers) |

### 4.1 Dataset reality check (verified 2026-11-27)

**No public dataset carries whole-image soil-food-web labels.** Everything that exists is
object detection, segmentation, or genus ID. That is the single most important fact in this
plan: the label taxonomy is ours to define and defend, and there is no benchmark to borrow.

| Dataset | What it really is | Use |
|---|---|---|
| **Central Texas Soil Fungi 2025** (CC BY 4.0) | **real soil**, aniline-blue smears, 10× and 40×, stage-micrometer calibration included | hyphae density / width calibration; best soil-real positive set |
| **Turfgrass nematodes** (U.S. Public Domain) | 5,380 whole-image, one nematode per image; 10×/20×/40× | whole-image labelling template; nematode *presence* only |
| **MD-AS-2025** (CC BY 4.0) | activated sludge, **not soil** | protozoa morphology pretraining |
| **TU_MyCo-Vision** (CC BY 4.0) | lab/fermentation fungi, **not soil** | hyphal morphology pretraining |
| **EMDS-7** (CC BY 4.0) | freshwater/wastewater organisms, 41 classes | protozoa/rotifer morphology pretraining |
| **Peat testate amoebae** (CC BY 4.0) | peat substrate, calibrated 0.32 µm/px | method template; amoeba morphology |
| **SinfNet / MicrobeTracker** (CC BY 4.0) | freshwater, 2021–2022 vintage | optional; verify visually before use |

Two rules follow: **open the imagery before believing a dataset card** (six of eight are not
soil), and **never let a class name from another modality leak into the rubric**.

The old weak-label build also left 1,312 clips (sliced from 44 of the videos) on the drive.
They are usable as extra perception material, but they are excerpts of the same 44 sources and
must never be counted as independent samples — a split that mixes them with their parent videos
leaks.

**Measured 2026-11-27:** 367 videos, 363 readable, 4 with no video stream, **84.1 hours** total.
The triage heuristic puts 93 videos (39.2 h) in the strong bucket, 221 in weak, 49 low. It is
demonstrably unreliable at the edges — an annotated tutorial frame scored 1.0, and a dark but
genuine amoeba video scored 0.13 — so the buckets order the queue, they do not classify it.

### 4.2 The reference library is the critical path

150 samples, ~300 short clips (10–20 s each), captured to one protocol: 400×, single field,
phone or eyepiece camera, no digital zoom, 2–3 fields per slide, five management contexts
(tilled annual, pasture, orchard, forest, compost). Stored on the Passport drive under
`/media/josh/MY_PASSPORT/bacillus-references/`. Full method:
[`spec/reference-library.md`](spec/reference-library.md).

Labelling method: **anchor-based binning, not scoring.** Six anchor clips define the spectrum
from strongly bacterial (bin 1) to strongly fungal (bin 6). Each new clip is watched once and
placed against the anchors — one bin, ~45 s. The bins are a **bacterial-to-fungal balance
gradient**, not succession stages. A second labeller bins 40 clips so the human ceiling is
measured before any model is trained, and 20 clips are group-labelled (bacteria / fungi /
protozoa bands) to anchor the names.

This gives us:

- a consistent ordering without pretending the boundaries are objective;
- a reference library that doubles as the product's "compare with" feature;
- far less labelling time than absolute scoring (hours, not weeks);
- a measurable human ceiling, so a model at κ 0.55 can be judged against the people, not a
  fantasy target.

### 4.3 Observations, and how they are produced

**One observation = a three-frame strip**, not a single still: the same field at t, t+0.5 s and
t+1.0 s, sent together. This matters because the guide identifies protozoa and activity by
*movement* — a flagellate twitches, an amoeba oozes, a ciliate glides. A still frame cannot show
any of that, and the model would be guessing. The strip costs three images per observation
instead of one, which is still cents per thousand.

The prompt and band definitions are in [`spec/observation-prompt.md`](spec/observation-prompt.md).
Per observation, the perception model outputs a fixed JSON. Ordinals 0–4 map onto the SFW
four-band vocabulary — 0 absent, 1 poor, 2 adequate, 3 good, 4 excellent/dominant — so the
model's output is already in the language practitioners were taught.

```json
{
  "schema_version": "1.0",
  "is_micrograph": true,
  "magnification": "400x",
  "bacteria_density": 3,          // 0 none … 4 very dense
  "bacteria_diversity": 1,        // 0 uniform … 3 many types
  "bacteria_activity": 1,         // 0 none … 2 active
  "fungi_presence": 2,            // 0 none … 4 dominant
  "hyphal_robustness": 1,         // 0 thin/pale … 2 robust/dark
  "fungal_network": 0,            // 0 none … 2 networks
  "protozoa_types": 2,            // 0 none, 1 = 1-2, 2 = 3-4, 3 = 5-10, 4 = >10
  "protozoa_activity": 2,
  "ciliates_present": false,
  "nematodes_present": true,
  "rotifers_present": false,
  "aggregate_structure": 1,       // 0 loose … 3 large dark aggregates + open space
  "clutter": 2,                   // non-living material / debris load
  "image_quality": {"focus": 3, "exposure": 2, "artefacts": ["bubble"]},
  "unsure_fields": ["protozoa_types"],
  "notes": "Free text for human review; never used to derive a group band."
}
```

Aggregation across strips is deliberately different per field:

- **presence / type diversity** → union across strips, not mean (an organism seen once still counts);
- **density / structure** → median with interquartile range (robust to one bad frame);
- **activity** → frame-difference motion energy plus the model's score;
- **confidence** → agreement across strips; wide disagreement lowers confidence.

### 4.4 Auto-labelling pipeline

1. **Inventory** the corpus: duration, resolution, sampled-frame quality, micrograph vs
   talking-head ratio. Nothing is labelled before this exists.
2. **Primary auto-label: DeepSeek V4.1-Flash.** It is vision-capable, 552B MoE (8B active
   input), max 1,024 tokens per image, up to 600 images per request. One observation is a
   3-frame strip, so ~50,000 observations is 150,000 images — about **$1 per 1,000
   observations**, or **$50–150** for the bulk pass. This is the bulk labeller.
3. **Same-family teacher: MiniCPM-V 4.7-35B-A3B** labels a stratified 5,000-strip subset on
   rented GPU. Purpose: produce distillation targets in the student's own tokeniser and catch
   DeepSeek's systematic quirks.
4. **Rubric pass (deterministic)**: applies the guide's rubric to the observation text →
   soft decision labels. No external API required.
5. **Disagreement triage**: agreement across DeepSeek / MiniCPM-35B / rubric scorer. Only the
   disagreements and low-confidence strips go to a human. Target ≤10% of strips. If a Jev key
   is available, it can audit a sample as an optional fourth opinion.
6. **Human audit** on a blind 200-strip sample, stratified by slide, never by strip.

### 4.4.1 Measure the human ceiling before measuring the model

Two humans label the same 200 strips. Report Cohen's κ (two raters). **If humans only agree at κ = 0.55, a
model at κ = 0.50 is at the ceiling, not failing.** This number must exist before any model
result is interpreted, or the project will chase a target that does not exist. It is the
cheapest and most important experiment in the plan.

Pilot gate: 300 strips, κ vs human. If κ < 0.6, fix the rubric and prompts and re-pilot. Only
then scale to 10k, and re-audit 200 fresh strips after scaling. Never design prompts and
evaluate on the same strips.

### 4.5 Licensing and provenance

Decided 2026-11-27 (§9, D4):

- **The corpus may be used for shipped weights.** This is a research project with no price
  target; the risk is accepted knowingly.
- **Provenance is the price of that decision.** Every clip records its source URL, channel,
  retrieval date and whatever licence is known. The data card states plainly that the training
  corpus is narrated YouTube microscopy and that the model is a research artefact.
- **Non-commercial datasets stay out of the training path** — LIVECell, Omnipose, Cellpose and
  similar. Their licences do not permit it, and no project decision can override a licence.
  They may be used for evaluation only, and are flagged in the results.
- **CC BY attribution** is preserved for every dataset that ships in the training mix.
- Dedup by md5 and perceptual hash before anything is labelled.

### 4.6 Capture protocol (reference library and users)

One page, shipped with the app, used for every reference clip. Without it the library is not a
library.

- **Optics:** 400× total (40× objective, 10× eyepiece) for assessment; 100× for a wide pass.
- **Camera:** phone at the eyepiece or eyepiece camera, 1080p30, **no digital zoom**, fixed white
  balance and exposure where the phone allows it.
- **Fields:** 3 fields per slide, 10–20 s each, slow pan and a slow focus sweep. Do not chase an
  organism.
- **Record:** magnification, soil:water ratio, rest time, sampling depth, composite vs core.
- **Avoid:** auto-exposure hunting, saturated highlights, shooting through a dirty eyepiece.

The same protocol is what makes a farmer's upload comparable to the reference library. If the
app cannot read the magnification, it says so and lowers confidence rather than guessing.

---

## 5. Training plan

| Step | What | Data | Method | GPU |
|---|---|---|---|---|
| T1 | Bulk auto-labelling | ~50k observations (3 frames each) | DeepSeek V4.1-Flash API | **API only** |
| T1b | Same-family teacher | 5k-strip stratified subset | inference, 35B-A3B, vLLM | 1× A100 40 GB, ~6 h |
| T2 | Student perception | auto-labels + 2k human-verified | LoRA, 1B, ms-swift | 1× A100 40 GB, ~15 h |
| T3 | Decision fine-tune | reference bins + rubric-scored observations (5k) | LoRA, MiniCPM5-2B | 1× A100 40 GB, ~2 h |
| T4 | Report SFT | 2k (decision JSON → report) pairs | LoRA / SFT, MiniCPM5-2B | 1× A100, ~3 h |
| T5 | Reference embeddings | 150–200 clips | VisRAG-Ret, frozen, index only | CPU |

**Recipes:** LoRA r 16, α 32, lr 1e-5 (perception), 5e-6 (text), cosine, warmup 0.1, bf16,
`packing=false`, `padding_free=false`, `max_slice_nums=36` image / 1 video. Merge adapters before
GGUF conversion.

**The rule that survives from Augury: loss is a liar.** Every gate below is a task metric. Train
loss is logged, never trusted.

Estimated compute: **$20–240** at current on-demand prices (A6000 48 GB ≈ $0.69/h, A100 80 GB
≈ $2.09/h), before the ×3–5 multiplier for re-runs. Budget **$600** all-in. Labelling API cost
is **$50–150** per 50,000 observations (three images each). **Compute is not the constraint; rubric design and human time
are.**

---

## 6. Evaluation

**Golden set:** 150 samples (not frames), human-labelled by group, split by sample so frames from one
slide never appear in both train and test. Stratified across soil contexts and capture devices.

**Small-n honesty:** a 15% test split is ~23 samples, so the κ estimate carries a 95% interval
of roughly ±0.18. Report the interval, not just the point. If a tighter number is needed, run a
separate 40-sample capture round — never move samples from train into test.

| Gate | Measures | Pass |
|---|---|---|
| **G0 — ingest** | micrograph vs non-micrograph classification | ≥95% precision, ≥90% recall |
| **G1 — observation** | per-field agreement with human, each observation field | ≥80% exact, ≥95% within one band |
| **G2 — groups** | per-group band agreement with human, sample level | ≥80% within one band, macro-F1 ≥0.7 |
| **G2b — balance** | 3-way bacterial/balanced/fungal agreement with human | ≥80%, κ ≥ 0.6 |
| **G3 — confidence** | high-confidence group calls are right | ≥85% of them |
| **G4 — faithfulness** | report claims traceable to the assessment JSON (50 reports, human audit) | 0 unsupported claims |
| **G5 — domain shift** | G2/G2b repeated on Josh's own scope footage | ≥70% within one band (lower bar; the honest test) |
| **G6 — abstention** | share of samples where the model says "uncertain" and is right to | reviewed manually; no target until G2 exists |

If G2 fails, the product still works as a **comparison tool** ("here is your sample beside the
two nearest references") and reports only the groups it can see, with `low` confidence on the
rest. It never invents a band to fill the template.

---

## 7. Build phases

| Phase | Deliverable | Exit criterion | Time |
|---|---|---|---|
| **0. Access + inventory** | corpus manifest; mount instructions; capture protocol; quality baseline | **Done 2026-11-27:** 367 videos, 363 readable (4 have no video stream), 84.1 h total; 93 strong-hint videos = 39.2 h; 221 weak, 49 low. Heuristic is triage only. | 2–3 days |
| **1. Rubric + schema + label UI** | observation schema; [rubric prompt](spec/observation-prompt.md); local review app (keyboard-driven) | schema frozen; UI labels 100 strips in <20 min | 1 week |
| **2. Reference library** | 150 samples / ~300 clips, binned; 20 group-labelled | human agreement measured; splits frozen | 2–3 weeks (Josh-dependent) |
| **3. Bulk labelling + student** | 50k labelled observations; 1B LoRA; G0/G1 results | G0 pass, G1 ≥80% | 1 week |
| **4. Decision layer** | group assessment from observations + reference comparison; G2/G2b/G3 | ≥80% within one band; balance κ ≥ 0.6 | 1 week |
| **5. Report + app** | offline app — local web UI (FastAPI + static page), video in → report out, JSON/HTML/PDF export; G4 | 0 unsupported claims; runs on CPU | 1 week |
| **6. Field test** | 10 real farmer samples; G5 | ≥70% within one band on own footage; failure modes written up | 1 week |

**Critical path:** Phase 2. Everything else can run in parallel with it; nothing can replace it.

---

## 8. Risks, ranked honestly

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| **Group bands are too subjective to learn** | medium | weakens the report | anchor-based binning; measure two-human agreement first; report only the groups that clear it |
| **Human label ceiling is low** (practitioners disagree) | medium | reframes the product honestly | report the human agreement explicitly; drop the group that fails and say so |
| **Domain shift** (YouTube → farmer's scope) | high | silent wrong answers | G5 on real footage; capture protocol; augmentation |
| **Corpus is not what we think** (talking heads, edited cuts, wrong magnification) | medium | wasted labelling | inventory before any model work |
| **YouTube IP exposure** | low (accepted) | reputational | research use approved; provenance documented; no commercial claims |
| **1B too weak for morphology** | medium | quality ceiling | teacher 35B labels; escalate shipped model to 8B/35B if G1 fails |
| **Users expect lab equivalence** | high | misplaced trust | never print biomass or a ratio; footer; report states "visual comparison, not a lab test" |
| **Farmer trust / adoption** | high | no use | reference library + confidence + honest footer; report leads with what they can verify |
| **Rented-GPU supply/cost** | low | delay | 1× A100 is enough for every phase |

**Odds, stated the same way as before:** a working demo on curated footage — 85%; a tool that
genuinely helps a farmer validate a read — 65–75%; adoption — 25–35%; anything a lab would
accept — do not claim it.

---

## 9. Decisions — resolved 2026-11-27

Full answers and sign-off: [`DECISIONS.md`](DECISIONS.md).

| # | Decision | Outcome |
|---|---|---|
| D1 | Decision model | OpenBMB only; no official model exists, so MiniCPM5-2B is fine-tuned as the decision layer. Jev optional, not required. |
| D2 | Reference library | All on the MY_PASSPORT drive (`/media/josh/MY_PASSPORT/bacillus-references/`). |
| D3 | Band naming | Public framework + team reading; no external expert required. The second-labeller check stays as validation. |
| D4 | Corpus IP | Approved for shipped weights; research project, no price target, provenance documented. |
| D5 | Shipping hardware | OptiPlex-class CPU: i5, 16 GB, no GPU. That is the bar. |
| D6 | Micrometer calibration | Out of scope for v1. |
| D7 | Output vocabulary | **Functional groups, not succession stages.** Bacteria, fungi, protozoa, nematodes, rotifers, plus the bacterial/fungal balance. Pioneer/middle/climax is removed from the product and the review UI. |

---

## 10. Next actions

1. **Phase 0 inventory is running** against the mounted corpus. It produces
   `data/inventory/manifest.csv`, `summary.json` and sampled frames.
2. When it finishes, review the micrograph-score distribution and the usable-hours estimate,
   then decide whether the corpus supports the teacher pass or whether more own footage is
   needed first.
3. Phase 1 starts with the 300-strip prompt calibration. The 45,672 frames already on the
   drive (from the old weak-label build) can seed that calibration — they do not need the
   inventory to finish.

Nothing is blocked on Josh. The plan is signed off.

## Appendix — what was discarded and why

See `archive/pre-reset-2026-11-27/README.md`. In short: four-class YOLO counting, bounding
boxes, CSV-of-counts, nematode enumeration, the ±20% count gate, and the P1/P2/P3 probe set.
The lesson kept: **probe before building**, which is why Phase 0 is inventory and Phase 2 is a
label-quality measurement, not a training run.
