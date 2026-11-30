# Bacillus Willis

**Soil-food-web microscope analyser.** A farmer records their own soil under a microscope;
the app tells them, in plain language, what is living in it — **bacteria, fungi, protozoa,
nematodes, rotifers** — how abundant each group is, and how the bacterial/fungal balance compares
to a library of reference samples.

Offline. Open-source. OpenBMB / MiniCPM end to end.

---

## Status — 2026-11-28

**Plan signed off 2026-11-27. Phase 0 complete; overnight barometer and pipeline built.**
All prior architecture and documentation is archived in `archive/pre-reset-2026-11-27/` and is
not current.

- Corpus: 367 videos, 363 readable, **84.1 h**; 39.2 h in the strong triage bucket.
- 150-sample calibration set labelled by DeepSeek; barometer in [`BAROMETER.md`](BAROMETER.md).
- End-to-end pipeline runs (video → strips → observations → decision → report).
- Human reference check ready: open `data/review/review.html`, guide in
  [`REVIEW-GUIDE.md`](REVIEW-GUIDE.md).
- GPU training kit written, not yet run: [`GPU-RUNBOOK.md`](GPU-RUNBOOK.md).
- Overnight detail: [`REPORT-2026-11-28.md`](REPORT-2026-11-28.md).

Ready ahead of approval:

- the build plan — [`PLAN.md`](PLAN.md)
- the machine-readable contracts — [`spec/observation.schema.json`](spec/observation.schema.json),
  [`spec/decision.schema.json`](spec/decision.schema.json)
- the user-facing capture protocol — [`spec/capture-protocol.md`](spec/capture-protocol.md)
- the corpus inventory tool — [`scripts/inventory_corpus.py`](scripts/inventory_corpus.py)

Decisions and their consequences: [`DECISIONS.md`](DECISIONS.md).

## What it is not

- Not a succession-stage classifier (no pioneer / middle / climax).
- Not species identification.
- Not bacteria counting, not biomass in µg/g, not hyphal length.
- Not a replacement for a commercial Soil Food Web laboratory test.
- Not cloud-dependent at runtime.

## Stack

| Layer | Model |
|---|---|
| Ingest / quality gate | classical CV + MiniCPM-V binary |
| Perception | MiniCPM-V 4.7-1B (shipped), 35B-A3B (teacher) |
| Decision | MiniCPM5-2B (default; swappable behind a JSON schema) |
| Report | MiniCPM5-2B (v1), AgentCPM-Report (long form) |
| Reference retrieval | VisRAG-Ret |

## The method it automates

The Mikroliv / Økologisk Landsforening *Do-It-Yourself Guide for Microscopy of Agricultural
Soil* (2020) visual criteria — bacteria density and variety, fungal presence and robustness,
physical structure, protozoa diversity. We use them to assign **group bands**; there is no
succession-stage output. Full text in `research/mikroliv.txt`; the rubric is in
[`PLAN.md`](PLAN.md) §2.

## Layout

```
PLAN.md                  the build plan (source of truth)
DECISIONS.md             signed-off decisions and consequences
BAROMETER.md             what DeepSeek could and could not identify
REPORT-2026-11-28.md     overnight report: what works, what does not
GPU-RUNBOOK.md           rent, train, merge, scale
REVIEW-GUIDE.md          how to do the human reference check
README.md                this page
spec/                    contracts: observation/decision/reference schemas, examples,
                         observation prompt, capture protocol, reference-library method
scripts/                 corpus inventory, contract validation
data/                    corpus manifests, frames, reference library, labels (never committed)
research/                source material and the source list
archive/                 superseded documents, kept for provenance
requirements.txt         Phase 0 python deps (pillow, jsonschema)
```

## Get it running

```bash
git clone https://github.com/RegeneratusLabs/bacillus-willis.git
cd bacillus-willis
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python3 scripts/check_contracts.py    # should print "contracts valid"
```

No corpus is needed to read or validate the contracts. The model stack (MiniCPM-V, MiniCPM5,
VisRAG-Ret) is installed separately on GPUs — see [`GPU-RUNBOOK.md`](GPU-RUNBOOK.md).

## Phase 0 — inventory the corpus

The corpus is 367 videos / 28 GB on the Passport drive (measured 2026-11-27).

```bash
sudo mount /media/josh/MY_PASSPORT
python3 scripts/inventory_corpus.py \
    --corpus /media/josh/MY_PASSPORT/augury-microbe-corpus \
    --out data/inventory
```

It writes `manifest.csv`, `frames.csv`, `summary.json` and sampled JPEGs. The
`micrograph_score` column is a triage heuristic for ordering the queue, not a classifier — open
the frames before trusting it.

Check the schema contracts at any time:

```bash
python3 scripts/check_contracts.py
```

## Non-negotiables

1. Functional groups, never species.
2. Bands and closest matches, never false precision.
3. Every report carries the "not a laboratory test" footer.
4. The model validates the user's method; it does not reveal soil truth.

## What is not in this repository

The corpus, sampled frames, labels and reference library live on local storage and are never
committed. Third-party source material (the Mikroliv guide, the UROS zine, Soil Foodweb course
PDFs) is **cited but not redistributed** — [`research/SOURCES.md`](research/SOURCES.md) carries
every URL, and the PDFs stay off-repo. Fetch them yourself to follow the sourcing trail.

## License

[MIT](LICENSE) © 2026 Regeneratus Labs.

Third-party documents summarised in `research/` and `spec/` remain under their own authors'
terms; the MIT license covers this repository's own code and writing.
