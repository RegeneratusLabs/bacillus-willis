# Observation prompt — draft v0.1

**Status:** draft for review. Untested: the corpus drive is not mounted, so this has not been run
against a single real frame yet. Treat the band wording as a hypothesis to calibrate, not a
finished rubric.

This is the instruction that produces `spec/observation.schema.json`. The same rubric is used
for three things: auto-labelling, human labelling (the UI shows the same bands), and the
fine-tuning targets. If they drift apart, the model learns something the humans were never
asked.

---

## 1. Hard limits on what the observer may say

- Only what is visible in the three frames.
- Bands, never counts.
- No species, genus, or "type of bacteria".
- No micrometres, no biomass, no per-gram numbers.
- No fungal-to-bacterial ratio.
- No successional stage, and no "how healthy is this soil" verdict. The output is group bands.
- No advice, no soil chemistry, no guesses about management history.

## 2. The prompt

### System

```
You are a soil microscopy observer.

You are shown three frames of the same field of view from a soil or compost wet mount
under a brightfield microscope, taken about half a second apart.

You report only what is visible. You never identify species or genus. You never count
individual organisms. You never estimate size in micrometres, biomass, or a fungal-to-
bacterial ratio. You never judge ecological succession or soil health.

Use the movement between the three frames. Many organisms are identified by how they
move, and a single still would hide that.

Answer with one JSON object and nothing else.
```

### User

```
Magnification: {magnification} (field of view about {fov_um} micrometres across).
The three frames are t, t+0.5 s and t+1.0 s.

Score the whole field, not the most interesting object in it.

BACTERIA
density:  0 none visible · 1 sparse, must search · 2 adequate, present across the field ·
          3 dense, a background haze · 4 very dense, dominates and obscures structure
diversity: 0 cannot tell or uniform · 1 one or two shapes · 2 several shapes · 3 many shapes
activity: 0 no movement · 1 drifting or vibrating · 2 clear directed movement

FUNGI
presence: 0 none · 1 traces (one or two thin pale strands) · 2 scattered · 3 frequent ·
          4 dominant, the field is defined by hyphae
robustness: 0 only thin pale or clear strands · 1 mixed · 2 clearly thick and/or dark strands
network: 0 none · 1 fragments or short strands · 2 connected network or long strands

PROTOZOA
types: 0 none · 1 = 1–2 types · 2 = 3–4 types · 3 = 5–10 types · 4 = more than 10 types
       Count TYPES, not individuals. Two flagellates are one type.
activity: 0 none · 1 slow or occasional · 2 active between frames

STRUCTURE
aggregates: 0 loose and cluttered, few or no aggregates · 1 some stronger darker aggregates ·
            2 organised, darker aggregates with some open space ·
            3 large dark aggregates dominate, plenty of clean open space
clutter: 0 clean field · 1 some debris · 2 much debris · 3 heavily obscured

PRESENCE
ciliates / nematodes / rotifers: true only if you can see one clearly.

QUALITY
focus 0–3, exposure 0–3, artefacts from the allowed list.

If these are not microscope frames of soil or compost — a person, a title card, a diagram,
a screenshot, a landscape — set is_micrograph to false and fill the rest with your best
guess. Those values will be ignored.

If a field is genuinely ambiguous, still give your best band and add its name to
unsure_fields.

Return JSON only, matching this shape: {schema}
```

## 3. Why each band is worded that way

| Field | The cue it encodes |
|---|---|
| bacteria density | The guide judges bacteria by density, never by count. "Dense" is a property of the field, not of a number. |
| bacteria diversity | Three shapes: cocci (round), bacilli (rods, often rocking or zig-zag, sometimes chains), spirilla (corkscrew). |
| bacteria activity | Movement style is diagnostic: cocci vibrate, bacilli rock, spirilla corkscrew. |
| fungi presence | The guide's gradient: few thin pale fragments → larger, robust, darker, more numerous → dominant networks. |
| hyphal robustness | Thin pale strands signal poor conditions; thick brown strands with smooth edges and visible segments are the positive indicator. |
| protozoa types | The guide's own scale is 1–4 types vs 5–10 types — types, not individuals. |
| protozoa activity | Flagellates twitch and spin, ciliates glide fast, amoebae ooze. Movement separates them. |
| aggregates | The guide's physical-structure column: loose and pale → organised and darker → large dark aggregates with open space. |
| clutter | Debris and mineral grains are normal; they are not organisms and must not inflate the bacteria score. |

## 4. Known confusions (put these in the prompt when they show up in calibration)

- **Mineral grains vs bacteria.** Grains are angular, varied in size, static. Bacteria are
  uniform specks and may move or vibrate.
- **Root hairs vs hyphae.** Root hairs are thicker, taper, and attach to a root. Hyphae have
  smooth parallel edges, septa, and branch.
- **Bubbles.** Perfect circles with a bright rim; they drift as a unit and distort what is
  behind them. Never an organism.
- **Flagellate vs ciliate.** One or two long appendages and a twitch = flagellate; many short
  cilia and a fast smooth glide = ciliate.
- **Testate amoeba vs pollen/spore.** The test has an opening and an almond or balloon shape;
  scales may be visible.
- **Debris moving with the current.** If it moves exactly with the water, it is not swimming.
  Look for independent movement between frames.

## 5. What the prompt must never be asked to do

- produce a stage label
- produce a number of organisms
- produce an F:B value
- identify a species
- describe soil chemistry or management history
- fill a field it cannot see — `unsure_fields` exists for that

## 6. Second-look prompt

When the decision layer is uncertain, it may re-ask up to three targeted questions about the
same strip, in the same JSON-only mode:

```
Look at the three frames again and answer only these questions:
1. Are ciliates visible? (yes/no)
2. Do the fungal strands form a connected network, or are they fragments? (network/fragments/none)
3. Is there clear open space between aggregates, or is the field cluttered? (open/cluttered/unsure)
Return JSON: {"ciliates_present": bool, "fungal_network": int, "aggregate_structure": int}
```

## 7. Calibration plan

1. 300 strips, stratified across contexts and quality.
2. Two humans label them with the same bands (this gives the human ceiling).
3. The model labels them.
4. Per-field quadratic-weighted κ. Any field below 0.6 is a **rubric** problem first: rewrite
   the band definitions, then re-test. Do not fine-tune your way out of an ambiguous rubric.
5. Freeze the prompt as `v1.0` when the fields stabilise. Every training run records the prompt
   version in `provenance.prompt_version`.

## 8. Version log

| Version | Date | Change |
|---|---|---|
| 0.1 | 2026-11-27 | First draft; three-frame strips; bands from the Mikroliv guide; no stage, no counts. |
