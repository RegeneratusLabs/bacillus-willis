# DeepSeek barometer — 150 calibration strips

> **Vocabulary change, 2026-11-28:** the succession-stage language (pioneer / middle /
> climax) has been removed from the product. This document is retained as the dated
> record of what was run; stage references below are historical.

**Date:** 2026-11-27 · **Method:** 18 parallel DeepSeek vision subagents, 10 samples each,
three-frame strips, 30 blind duplicates · **Nothing here is ground truth.**

## Headline

| Measure | Result |
|---|---|
| Samples labelled | 150 primary + 30 blind duplicates |
| **Not microscope imagery** | **53 / 150 (35%)** |
| Overlay in frame | 74 / 150 (49%) — 46% even among true micrographs |
| Confidence | 51 high · 63 medium · 36 low |
| Mean fields marked "unsure" | 1.49 per sample (protozoa types most often) |

**DeepSeek is a usable bulk weak-labeller for coarse presence, not a reliable grader.**
It reliably distinguishes whether something is there. It does not reliably place it on a
fine ordinal band.

## Self-agreement (blind duplicates, 22 pairs where both were micrographs)

| Field | Exact | Within one band | Read |
|---|---|---|---|
| protozoa_types | **0.86** | 1.00 | strongest field; types are countable at this scale |
| bacteria_diversity | 0.68 | 0.91 | usable |
| bacteria_activity | 0.55 | 1.00 | direction is right, exact band unstable |
| protozoa_activity | 0.55 | 0.96 | usable |
| aggregate_structure | 0.41 | 1.00 | ordering good, banding weak |
| bacteria_density | 0.36 | 0.77 | weak exact, coarse trend only |
| clutter | 0.32 | 0.77 | weak |
| fungal_network | 0.27 | 1.00 | ordering good, banding weak |
| **fungi_presence** | **0.14** | 0.73 | **worst field** — do not trust a single call |
| hyphal_robustness | 0.91 | 0.96 | misleading: 81/97 samples scored 0 (degenerate) |

Booleans: `nematodes_present` 0.93, `rotifers_present` 0.97, `ciliates_present` 0.50,
`is_micrograph` 0.73.

## What this means

1. **Do not use a single model call as a label.** Use multiple calls and take consensus, or
   route disagreement to human review. The duplicate experiment exists to prove this.
2. **Grade at the sample level, not the strip level.** One strip undercounts protozoan
   diversity, which is a core rubric input. Capture 2–3 fields per sample.
3. **The gate is a trained model, not a prompt.** 35% of the corpus sample was not
   microscope imagery, and the one-shot 1B gate called a real compost-tea field "not a
   microscope" because it had captions. Train the gate on hard negatives.
4. **Overlays are half the corpus.** Training on them teaches text reading. Mask or exclude.
5. **Confidence is informative.** 36 low-confidence samples are the review queue; do not
   spend human time on the 51 high-confidence ones first.

## Stage distribution (deterministic rubric over 97 micrographs)

| Stage | Count |
|---|---|
| pioneer | 84 |
| middle | 12 |
| climax | 1 |

**Treat this as a bug report on the rubric, not a finding about soil.** Three confounds:

- one strip per sample, so protozoan diversity is undercounted (66/97 scored "1–2 types");
- 50/97 samples had fungi at 0 and 81/97 had hyphal robustness 0, so the fungal column
  cannot lift anything into middle or climax;
- the corpus is close-up YouTube footage, not survey fields taken with the guide's protocol.

Balance bands are less degenerate: 34 bacterial-leaning, 51 balanced, 12 fungal-leaning.

## What to do tomorrow

- Train the perception model on these labels, then re-run the same 150 and compare — the
  barometer becomes a before/after, not a one-off.
- Human-review the 36 low-confidence samples first (`data/review/review.html`).
- Add 2–3 fields per reference sample when capture starts.
- Keep DeepSeek for bulk weak labels; use consensus of 2–3 calls, not one.

Full numbers: `data/labels/analysis.json` and `data/labels/decisions.json`.

## Confidence is not calibrated to self-agreement

On the 22 both-micrograph duplicate pairs, mean exact agreement across the ten ordinal
fields:

| Model confidence | n | Mean exact agreement |
|---|---|---|
| high | 0 | — (no pair qualified) |
| medium | 14 | 0.45 |
| low | 8 | 0.60 |

Overlay did not make agreement worse (0.54 with overlay vs 0.46 without, n = 13 / 9).

The sample is small and none of this is significant, but the direction is clear enough for
one rule: **do not prioritise human review by model confidence alone.** The `unsure_fields`
count is a better signal of genuine ambiguity, and the review queue should keep both.
