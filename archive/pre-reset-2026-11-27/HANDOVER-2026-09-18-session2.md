# BACILLUS WILLIS — Session 2 Handover

**Date:** 2026-09-18 (session 2) · **Machine:** Victus (Fedora 43, RTX 3060 Laptop 6GB)
**Author:** coding agent (DSH), for Josh
**Supersedes for *scoping*:** `HANDOVER-2026-09-18.md` (session 1) and `handover.md` (2026-08-12)
**Status:** Scope substantially reframed. No code written. No probes run. Awaiting more Mikroliv-style source material from Josh before the plan is finalised.

---

## 1. READ THIS FIRST — the scope changed

The locked four-class architecture (YOLO detection of bacteria / fungi / protozoa / nematodes + counts + confidence intervals + CSV) is **not what Josh wants, and the evidence says it was never achievable.**

**What Josh actually wants, in his words:**

> "Enabling a farmer to upload microscope work and get verification of their findings based on crude methods as created by the soil food web organisation. I don't need hyphae length, I need a report that states: *You have a high bacterial to fungal ratio and a healthy population of protozoa.* Nothing technical, nothing precise, just validation or assistance for farmers and amateur soil microscope users."

**Target audience (locked):** farmers and amateurs who own a microscope, practising the crude Soil Food Web / Mikroliv method. **Not** researchers. **Not** labs. **Not** phone-edge.

**The reframe in one line:** this stopped being a *measurement* problem and became a *classification and comparison* problem. Every hard requirement dissolved with that change.

**Do not re-litigate the old architecture.** It is superseded. If a future session finds itself writing bounding-box tooling, something has gone wrong.

---

## 2. The single most important source document

**Mikroliv / Økologisk Landsforening — "Do-It-Yourself Guide for Microscopy of Agricultural Soil" (2020)**
Katelyn Solbakk (Mikroliv) with Janne Aalborg Nielsen. 25 pages.
`https://www.mikroliv.no/Microscope%20guide%20-%20English.pdf`
(Mirror that renders as text if the PDF fails: `https://r.jina.ai/<url>`. The direct `curl` works but times out slowly — allow ~45s.)

**Licence:** free to download, copy and distribute **for non-commercial use**. Citations must credit the source. **Do not redistribute their photographs in our product** — build our own reference set following their rubric, or approach the authors (an ecological farming association; likely cooperative).

### 2.1 What the guide establishes — the three-stage framework

The guide's evaluation chapter organises soil into **three stages of ecological succession**, defined by visual characteristics:

| Characteristic | **Pioneer** | **Middle succession** | **Climax** |
|---|---|---|---|
| Bacteria | Dense, few cell types, little active movement | In balance with fungi | Less dense, more types, may be more active |
| Fungi | Very few; thin, pale/clear fragments | More noticeable; larger, more robust, more numerous, often darker | Clearly dominant; large robust networks, various colours and sizes |
| Physical structure | Lots of loose material, cluttered/messy, few or no large aggregates, non-living material pale/clear | Cleaner, more "organised", stronger darker aggregates, some open space | Large dark aggregates dominate, plenty of clean open space |
| Protozoa | Few; mostly small flagellates, low diversity (1–4 types) | Easier to find, larger, more active, better diversity (5–10 types) | Easy to find, active, highly diverse |
| Overall biodiversity | Low — must search for signs of life | Moderate — easy to see signs of life | High — many obvious signs of life |
| Context | Disturbed/agricultural; weed-dominated | Transition | Minimal disturbance; forest-like |

**This table is the training specification.** Three classes, publicly defined, already how the target user thinks. It replaces the old four-class per-organism detection scheme.

### 2.2 The guide independently kills bacteria counting

- It states bacteria are "often just 1 μm in diameter" and **shows a diagram of how tiny they are at 400× in a 500 μm field** — drawn as specks.
- **Critically: the guide never asks the user to count bacteria.** It assesses them by *density* and *diversity of cell types*.
- Same for protozoa: the guide's own scale is **"1–4 types" / "5–10 types"** — counting *types*, not individuals.

**Conclusion: the method itself is a coarse visual classification, not a counting exercise.** This is the strongest possible validation that Josh's instinct is right and the old architecture was wrong.

### 2.3 Protocol facts from the guide (differs from the earlier thesis)

- **Sample prep: 5 g soil + 145 g water (≈1:29), shake gently 5 min, rest 2 days** with lid loose. The 2-day rest is to let dormant protozoa excyst.
- **Magnification: analysis typically at 400×**; 100× for larger areas and faster-moving organisms.
- **Field of view: 500 μm across** at 400× (implies eyepiece FN ≈ 20 at 40× objective).
- **Organism sizes given:** bacteria ~1 μm; fungal hyphae 2–6 μm diameter; amoebas 10–50 μm; flagellates 3–10 μm; ciliates 10–80 μm; rotifers and nematodes photographed but **not counted**.
- **Nematodes and rotifers are observed, not enumerated.** No extraction step is part of this method. (This closes the earlier open question — for this audience, do not attempt a nematode number.)

---

## 3. Verified state of the machine (session 2)

| Check | Result |
|---|---|
| Workspace | Only `PROJECT.md`, `handover.md`, `HANDOVER-2026-09-18.md`. **No git. No code.** |
| Corpus symlink | Dangling. Corpus is on the ASUS, not the Victus — expected. |
| GPU | **RTX 3060 Laptop 6GB**, driver 580.126.18 loaded, `/proc/driver/nvidia` enumerates it — but **no `/dev/nvidia*` device nodes** → `nvidia-smi` fails, `torch.cuda.is_available()` = False |
| **Secure Boot** | **ENABLED** — the documented cause. Enrol the akmods signing key, or disable Secure Boot. |
| DSH sandbox | `/dev` read-only + `no-new-privileges` → **CUDA unreachable from the agent session.** All training runs from a normal host terminal. |
| **HF caches** | **BOTH READ-ONLY** — `~/.cache/huggingface/hub` and `/data/cache/huggingface/hub` fail `touch`. Unsloth silently redirects to `/tmp/huggingface_jthomson` (evaporates). **Set `HF_HOME` to a writable path before any model work.** |
| Disk | **35 GB free on `/data`, 37 GB on `/home`.** Full weak-label set extrapolates to ~55–60 GB. Never pull the corpus whole. |
| Tailnet | ASUS `100.100.173.64` reachable, ~13 ms, SSH :22 open. `tailscale` active. Targeted `rsync` works. |
| Reusable | `~/AUGURY`: working llama.cpp, LoRA→merge→GGUF scripts, `MiniCPM5-1B-AUGURY-Q4_K_M.gguf`, DINOv2-base + SigLIP2 cached. MiniCPM5-1B weights in HF cache (2.1 GB). |
| Local cache | `models--openbmb--MiniCPM-V-4.6` and `-gguf` present but **empty (4.0K) — not downloaded.** |
| Python env | torch 2.11.0+cu130, transformers 4.57.6 (**4.6 needs ≥5.7.0**), peft, bitsandbytes, trl, datasets present. **No unsloth, no ultralytics, no cv2.** |
| Storage for tools | gradio, fastapi, flask present. No label-studio, no fiftyone. node v24.14.0, pnpm 11.0.9. |

---

## 4. Revised success odds (the honest numbers)

| Definition of "working" | Estimate |
|---|---|
| A demo that runs and looks good on existing footage | 85–90% |
| **A tool that helps a farmer validate their read against the guide's three-stage framework** | **70–80%** |
| Above, plus real adoption | 25–35% |
| Anything a commercial lab would accept, or a defensible bacteria count | **0–5% — do not attempt** |

**Why 70–80%:** the task is now a three-way image classification using visual properties the guide itself teaches. No object detection, no counting, no tiny-object floor, no hyphae length, no per-gram scaling.

**Why not higher — the one honest brake:** the guide says of middle succession, verbatim, *"It will likely take some experience before you can recognize this."* We are asking a model to make a call the guide says takes humans practice. **Therefore the output must be "closest match", never "verdict".**

**Remaining risk, ranked:**
1. **Domain shift** — a model trained on public datasets will likely fail on a farmer's own scope. Fails *invisibly* (boxes/answers still appear, just wrong). Only fixed by real footage. **Test this first, before building anything.**
2. **Middle succession is genuinely hard** — see above.
3. **Adoption and trust** — a farmer must believe the result enough to act on it.
4. **Enough varied training footage** across scope types and sample preps.

---

## 5. What the plan now collapses to

### KILL (do not build)
- YOLO object detection, bounding boxes, per-object counting
- Hyphal length measurement, µm/px calibration, per-gram scaling
- The ±20% count-accuracy gate (evidence says unreachable: nearest published analogue got AP 0.7–0.8 common, **recall 0.33 for rare classes**)
- Object-level verification tooling (box drawing)
- The four-class architecture and CSV-of-counts contract

### KEEP
- **Readiness check** — is this microscope footage at all (reject talking heads/title cards); note magnification. Still necessary.
- **Activity/motion** as a supporting signal — the guide uses activity as an input, and it is the one thing video gives that stills cannot.
- **Provenance + caveats** in the output — non-negotiable honesty layer.
- **Human verification loop** — but now **whole-image labelling**, not box drawing. Dramatically easier to recruit for.

### NEW CORE
- **A three-way image classifier**: Pioneer / Middle / Climax, on field-of-view crops.
- **A reference library** of labelled sample clips, organised by the guide's rubric.
- **The report** states closest match + per-characteristic confidence + two nearest reference samples for comparison.

### New report sketch (target output)

```
   YOUR SAMPLE — 4 June
   ──────────────────────────────────────────
   Closest match            MIDDLE SUCCESSION

   Fungi        more noticeable than pioneer
   Bacteria     in balance with fungi
   Protozoa     present, active — moderate diversity
   Structure    darker aggregates, some open space

   In plain words: your soil is transitioning toward
   a fungal-dominated, better-aggregated system.
   That's a good trajectory.

   Confidence: MEDIUM (matches on 4 of 5 characteristics)
   Compare with:  [ref sample]  [ref sample]
```

### Recommended build order
1. **v0 — reference library, no AI (days).** 30–50 short clips labelled by a human on the succession spectrum + protozoa activity. Farmer uploads a clip, sees the 3 nearest labelled examples side by side. Tests the *real* risk (do farmers want it) before any model exists. Also harvests labelled training data for free.
2. **v1 — the classifier (weeks).** Three-way classification on the v0 data. Runs offline, CPU-viable.

### Footer that must appear on every report
> *"This compares your sample against a published assessment framework and a library of reference samples. It is not a laboratory test."*

**Why it matters:** the tool validates a farmer's *method*, not soil truth. If their assessment is wrong, the tool will confidently agree. That is acceptable and correct for this audience — but it must be said plainly. Getting this sentence wrong turns an honest product into a confident machine that agrees with people who are mistaken.

---

## 6. Dataset survey results (from the research subagent, session 2)

**Headline: no public soil wet-mount boxed dataset exists.** But several are directly usable as *pretraining* or for specific classes.

| Dataset | URL | Licence | Contents | Verdict |
|---|---|---|---|---|
| **MD-AS-2025** | [Zenodo 15210103](https://zenodo.org/records/15210103) | CC BY 4.0 | 5,821 VOC boxes — protozoa (testate amoebae, ciliates), **nematodes, rotifers**; brightfield, 10× obj | Best single match; useful for protozoa/rotifer/nematode classes |
| **TU_MyCo-Vision** | [Zenodo 16274901](https://zenodo.org/records/16274901) | CC BY 4.0 | 1,504 tiles, fungi, **100×/200×/400× brightfield**; YOLOv11m mAP@50 **73.5%** | Best fungi match + a published baseline recipe |
| **Central Texas Soil Fungi** | [IEEE DataPort](https://ieee-dataport.org/documents/central-texas-soil-fungi-segmentation-2025) | CC BY 4.0 | 16.4 GB soil-smear hyphae masks + **stage-micrometer calibration** | Only true soil-smear brightfield set. **Login-gated.** |
| **Testate amoebae in peat** | [Zenodo 14609759](https://zenodo.org/records/14609759) | CC BY 4.0 | 5,928 train / 2,415 val, 0.32 µm/px brightfield | **The method template** — closest published pipeline |
| **EMDS-7** | [figshare 16869571](https://figshare.com/articles/dataset/EMDS-7_DataSet/16869571) | CC BY 4.0 | 2,365 imgs, 13,216 boxes, 42 classes at **400×**; incl. **rotifer** boxes (~325), ciliates, Euglena, and a large "unknown/impurity" class = debris analogue | Direct download verified. Useful for rotifers/protozoa |
| **SinfNet** | [Zenodo 14991205](https://zenodo.org/records/14991205) | CC BY 4.0 | Protists / amoebae / nematodes, 400×, 2584×1936; YOLOv3 boxes + UNet masks | Useful; **no peer-reviewed paper — treat its numbers as unverified** |
| **Turfgrass nematodes** | [Ag Data Commons](https://doi.org/10.15482/USDA.ADC/27244674) | U.S. Public Domain | 5,380 images, live soil-extracted nematodes; **classification only, no boxes** | Verified downloadable (HTTP 206). Best permissive hand-annotation pool |
| **MicrobeTracker YOLO_TD** | [Roboflow](https://universe.roboflow.com/microbetracker/yolo_td) | CC BY 4.0 | 992 images, 8 classes: nematode, rotifer, amoeba, ciliate spp., Euglenid, Daphnia | Good class match. **Roboflow account required; Cloudflare blocks scripts.** Modality inferred, not confirmed |
| **DeepBacs / Omnipose / Partaker / SyMBac / LIVECell / PBC Gram** | various | mixed (several **NC**) | Bacteria at 79 nm/px, phase contrast | **Pretraining only.** Note SyMBac = synthetic generation (the field's workaround for no real bacteria data) |

**Licence hygiene:** DeepBacs, Partaker, ECT, SyMBac, MD-AS-2025, the peat amoebae set, EMDS-7, TU_MyCo-Vision, PBC = **CC BY 4.0 (commercially usable with attribution)**. Omnipose, Cellpose, LIVECell and non-CC0 BBBC sets = **non-commercial**. Cell Tracking Challenge requires **written permission**. Keep to the CC BY pool to preserve a commercial path.

**Access reality:** Zenodo **metadata API works** (licences/sizes verified first-hand) but **file downloads are intermittently rate-limited (403)**. figshare, USDA Ag Data Commons, Broad BBBC S3 and LIVECell downloads **were confirmed byte-level**. Re-test Zenodo from a clean network before building a pipeline on it.

**Mandatory first task in any dataset phase: open the imagery and look at it.** Two of these are only *probably* microscope imagery and nobody has confirmed visually.

### Published performance envelope — plan against this, not optimism
The closest published analogue (peat testate amoebae, YOLOv8-M **ensemble of 10**, brightfield soil-substrate smear, ~5,000 training images):
- Common classes: **AP ≈ 0.7–0.8**
- Rare class (24 individuals in 1,872 images): **recall 0.33**, precision 0.88
- **COCO-pretrained weights gave NO benefit over random initialisation**
- **Ultralytics' default augmentation "performed poorly"** on microscopy — they retuned it (rotation ±180°, reduced scale jitter, up/down flip, lower mosaic, higher mix-up)
- **YOLOv8-NANO underperformed SMALL/MEDIUM/LARGE**
- Throughput 0.31 s/image on an A6000

**Also relevant:** in colony counting, tiling at native resolution — not model size — was "the dominant factor". Resizing a 1920-px frame to YOLO's default 640 destroys small objects (4 px → 1.3 px).

---

## 7. OpenBMB model selection (unchanged from session 1)

| Model | Size | Fit |
|---|---|---|
| **MiniCPM-V 4.5** | 8B | **Recommended narrator.** Accuracy leader, video ≤128 frames, lowest hallucination, cloud-trainable |
| **MiniCPM-V 4.6** | 1.3B | Worth testing — if adequate, the product gets far cheaper |
| MiniCPM-V 4.6-Thinking | 1.3B | Not needed — explanation, not reasoning |
| MiniCPM-V 2.6 | 8B | Fallback; one-click Ollama |
| MiniCPM-o 4.5 | 9B | Later — voice ("ask the microscope") |
| MiniCPM5-1B | 1B text | Privacy-safe option — cannot see footage, so cannot leak it |

**Untested but highest-value question:** does the narrator need vision at all? If it only turns structured findings into a paragraph, a text-only model or even a **template** may suffice — removing an entire training project. **Probe this before training anything.**

**Toolchain warnings (from session 1 handover, still valid):** Unsloth does NOT support MiniCPM. transformers ≥5.7.0 required for 4.6. `max_slice_nums` 9→3 in `preprocessor_config.json`. Merge LoRA into base before GGUF conversion. **Loss is a liar** — Augury had train_loss 0.068 with 8% top-1.

---

## 8. Scientific honesty — the caveats that must survive into the product

1. **The commercial Soil Food Web test is NOT a brightfield wet mount.** Earthfort's bacterial and fungal channels use **epifluorescence** (FDA/FITC), protozoa use an **MPN serial-dilution assay** (up to 5 days), nematodes use **Baermann extraction**. Only hyphae are slide-based. **We are automating the amateur brightfield practice, not the commercial lab test.** Do not claim equivalence. *(Source: second-hand PDFs, repeated across three Earthfort documents — believed but not independently confirmed.)*
2. **"Acridine orange at 400×" is folklore** — it appears in no SFW/Earthfort/SFI document retrieved; it belongs to the academic AODC literature. The MATE thesis's field-by-field numbers (1:10, 0.05 mL, 22×22 mm, 20/5 FOV, 3,044 fields/coverslip) are **one third-party source and should be labelled as secondary.** No commercial vendor publishes a full SOP. *(Verified arithmetic: 484 mm² coverslip ÷ 0.159 mm² field = 3,044 — internally consistent.)*
3. **Bacteria are not countable at 400× brightfield, for physical reasons.** Published work: only **2.7–13.7%** of cells detach from the soil matrix under Nycodenz density-gradient separation; **59–67% of cells are <1.2 μm**. The binding constraint is **contrast and occlusion, not resolution** (Abbe limit 0.2 μm is not the limit here). Mikroliv's own report says "greater magnification is needed to count them". A 1934 paper's plate legend admits figures were *"retouched in order to make the organisms clearly visible among the soil colloids."*
4. **Manual microscopy does not reliably measure even what it claims.** Nematode Maturity Index by microscopy vs 18S eDNA: **R² = 0.054**. We cannot build software more accurate than the instrument.
5. **Therefore the footer in §5 is load-bearing, not decorative.**

---

## 9. Open questions for Josh — DO NOT RESOLVE ALONE

1. **Succession stage as the headline** — is Josh happy for the report to lead with "closest match: Middle Succession" rather than an F:B ratio number? The guide frames it this way and it is the more honest output, but it is a step from the "F:B ratio" language in the original brief. **This was asked and not yet answered.**
2. **Reference library licensing** — the Mikroliv guide is non-commercial. Proposal: follow their rubric but build our own image set. Confirm, or decide whether to approach the authors (Økologisk Landsforening / Katelyn Solbakk — an ecological farming association, likely cooperative).
3. **More source material incoming.** Josh is sending additional resources to define "the level of achievement" he wants. **Wait for these before finalising the plan.** He said this should have been more explicit from the start.
4. **Corpus drive status** — session 1 said the drive is on the ASUS and healthy (363 videos, 29.5 GB). Josh said a report is coming. Unconfirmed from this machine.
5. Retire the daily cron if it stays at 0 new targets/day (session 1 finding).
6. Whether to resume the interrupted weak-label build (1,312 clips / 45,672 frames from 44 of 363 videos, dead since 2026-08-07). **Likely now moot** — we no longer need 370,000 frames for a three-way classifier.

---

## 10. What the next session should do

1. **Read the incoming Mikroliv-style resources first.** They define the target. Do not plan before reading them.
2. **Do not write model code.**
3. **Do not re-derive the scope** — §1 and §2 above are the settled position.
4. Consider the **one-hour domain-gap test**: get ~60 minutes of real microscope footage (Josh's own or from the corpus), run an off-the-shelf classifier over it, and find out *how* it fails. This retires the top risk faster than any planning.
5. Finalise the plan against the succession framework once the incoming resources are in.

---

## 11. Corrections to the record

Things asserted earlier in the project that are now known to be wrong or unsupported:

- ❌ "YOLO counts 4 classes with confidence intervals; CSV is the contract." → Superseded. Coarse succession classification is the goal.
- ❌ "Bacteria counting is in scope at 400×." → Not achievable, and **not what the method or the guide asks for.**
- ❌ "Nematodes are a v1 class." → Not enumerated in this method; the guide observes but does not count them.
- ❌ "The ±20% count gate is the target." → Unreachable per the closest published evidence.
- ❌ "The user is a researcher wanting defensible numbers." → The user is a farmer/amateur wanting validation.
- ❌ "Live microscope mode is a v1 requirement." → Upload-based batch mode; live is deferred.
- ⚠️ "The Soil Food Web method = acridine orange at 400×." → Folklore. Commercial test is epifluorescence + MPN + Baermann.
- ⚠️ "Microliv/NORSØK-style practice contradicts counting." → Actually *supports* the classification approach; the guide itself is a coarse visual rubric.
- ✅ "Probe before building." → **Still non-negotiable.** Nothing has been validated yet. No probe artifacts exist.

---

## 12. Josh's working style (for the next agent)

- Plain language, analogies, one concept at a time. Beginner being guided through.
- **Direct: answer first, then reasoning.**
- Fine with hard truths ("the model can't do this"). **Hostile to spin.** No hype, no "should work", no fabricated results.
- Wants plans **in chat**, decisions explained. Wants a high-level pass first, then drill-down on request.
- He owns product vision, scoping, and any call about what v1 is. The agent owns execution and evidence.
- Reads the numbers. Quote real ones or say "unverified".
- Just came off Augury, where "probe before you build" cost real time and is now non-negotiable.
