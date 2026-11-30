# DIY soil microscopy: how practitioners work, and what they expect a report to say

*27 Nov 2026. Primary source: 25-page "Do-It-Yourself Guide for Microscopy of Agricultural Soil" (2020), Katelyn Solbakk & Janne Aalborg Nielsen, Mikroliv / Økologisk Landsforening ([PDF](https://www.mikroliv.no/Microscope%20guide%20-%20English.pdf)). **[UNVERIFIED]** = not confirmed in a primary source; *inference* = my reading.*

## 1. The rubric: three stages of succession

No scores, no counts, no thresholds: the user places a sample on a succession spectrum by judging five characteristics at once ([pp. 21–22](https://www.mikroliv.no/Microscope%20guide%20-%20English.pdf)):

| Characteristic | Pioneer | Middle succession | Climax |
|---|---|---|---|
| **Bacteria** | Possibly dense, but few signs of diverse cell types or active movement | In balance with fungi; "It will likely take some experience before you can recognize this" | Less dense, but more cell types, possibly more active |
| **Fungi** | Very few; mostly thin, pale or clear fragments | More noticeable; hyphae larger, more robust, more numerous, often darker | Clearly dominant over bacteria; easy to find large, robust networks of various colours and sizes |
| **Physical structure / aggregates** | Loose, cluttered, messy, few or no large aggregates; non-living material mostly pale or clear | Cleaner, more "organised"; stronger, darker aggregates, some open space between them | Large, dark aggregates with plenty of clean, open space |
| **Protozoa** | Few; mostly small flagellates, low diversity (e.g. 1–4 types) | Easier to find, larger, more active, better diversity (e.g. 5–10 types) | Easy to find, active, highly diverse |
| **Overall biodiversity** | Low; you must search for signs of life | Moderate; signs of life easy to see | High; many obvious signs of life |


**Context is not a row.** The table has five. Context lives in the prose: disturbance "pushes soil back to an earlier stage", and "It is very common for agricultural soil to be in the pioneer category." The judgement is comparative — never organisms per gram — and the guide's "next steps" table pairs each limiting condition with an action, which turns observation into advice.

## 2. Sample prep, and why each step exists

| Step | Detail | Why |
|---|---|---|
| Sampling | Clear vegetation; soil 0–5 cm; repeat around the plot and mix | Top 5 cm is the living layer; compositing averages patchiness |
| Dilution | **5 g soil : 145 g water** (~1:29) | Thin enough for 400x, fixed so samples compare; numbers stated, rationale *inference* |
| Agitation | Seal, shake **gently 5 minutes** | Disperses aggregates; gentle to avoid lysing cells (*inference*) |
| Rest | Lid loosened, **undisturbed two days** | Protozoa "rest in a dormant state called a 'cyst'… Allowing the sample to rehydrate gives them a chance to 'wake up'." You may look at once but "will likely find more organisms after the waiting period" |
| Loading | Re-shake, pipette mid-column, let heavy particles drip out; drag coverslip from one edge | Debris "will not fit properly under the cover slip"; jar-bottom material "too dense to look at"; cover glass "very thin, sharp, and fragile" |

Start low, focus, then go up: **400x routine**, **100x** for large areas and fast organisms that flee a 400x field. At 400x the field is **500 µm across**, so a 1 µm bacterium is ~1/500 of the frame. For comparison, the Soil Food Web School requires camera viewable area **≥200 µm wide** and ≥5 MP with smooth video ([FAQ](https://school.soilfoodweb.com/bundles/advanced-soil-microscopy)).

## 3. What the guide admits is hard

Exact passage, middle-succession bacteria cell: **"Bacteria and fungi are in balance. It will likely take some experience before you can recognize this."** 

Named difficulties: naked amoebae are "more difficult to spot… because their movement is often slow"; flagellate vs ciliate (one or two long flagella vs many cilia); bacteria at the resolution edge; noticing "the movement of soil particles before you see the organism itself." Beginner traps it pre-empts: coarse focus at high power (crushes the slide), the jar bottom, a white lost field (fix: lowest power, or focus the glass edge), and razor-thin depth of field — "Keep one hand on the fine focusing knob and continuously adjust the focus 'up and down'."

## 4. What other practitioners ask people to record

- **UROS / mikroBIOMIK zine (2021)**, strictest amateur source: state a precise question first ("is there a difference between the mulched part and the bare part?"), **≥3 samples per plot**, "treat all samples exactly the same", constant waiting time, "pipette the same amount and density", "scan the slide systematically and note each organism (sometimes you have to estimate)", and if replicates disagree, "do more rounds of counting" ([PDF](https://archive.org/download/UROS-soil-microscopy-guide/Soil_Micro_Zine_En_print_text.pdf)).
- **Soil Food Web School/Institute** counts by **functional group** — bacteria, fungi, protozoa, nematodes. SFI: "You cannot ID the cells you see to the species level. Often not even to genus. You can however, get an idea of how much the KINDS… are changing." A practitioner walkthrough is "the first of **five readings**", plus a nematode scan and bacterial count ([video](https://www.youtube.com/watch?v=p5AAcRDjlM4)).
- **Soil Ecology Lab (UK)** has students count into a spreadsheet that is at once "the counting tool with a clear, automated report at the end", protocol reminder and ID key ([course](https://soilecologylab.co.uk/product/soil-food-web-1-day-microscopy-intensive-november-2026/)).
- **Commercial reports**: Spring Hill promises bacterial and fungal biomass, F:B ratio, protozoa and nematode numbers, beneficial vs detrimental flags, and a follow-up call ([page](https://springhillsoil-lab.ca/soil-analysis/)). A real report ([Soil Terroir](https://soilterroir.com/wp-content/uploads/2021/12/Results_2021-11-30.pdf)) gives per metric **value / recommended range / SD / verdict / precision comment** ("Few target organism were present and variability was very high. Precision is very low."), plus plant-succession stage.

**Farmer register.** Plain and encouraging: "Low overall biodiversity. Need to search for signs of life"; "the sample looks 'clean'"; "Congratulations. You are doing a great job!!" Reports read as verdicts plus actions, not tables.

## (b) What a report must contain to be trusted

1. **Magnification, field-of-view width, fields counted** — otherwise counts are uninterpretable.
2. **Prep metadata** — depth, composite vs core, soil:water ratio, rest time, replicates. UROS's method is holding these constant; omit them and season-to-season comparison fails.
3. **Functional groups, not species** — species ID is impossible; naming species overclaims.
4. **A reference range tied to context** (plant type, succession stage, soil vs compost) — the trust anchor.
5. **A precision statement** — the clearest trust signal in the sample report; "too few organisms, precision low" is a legitimate output.
6. **A one-line verdict plus a plain action**, and **explicit limitations** (one snapshot; sampling dominates; consumer optics cannot resolve bacteria).
7. **The succession call with its evidence**, so a farmer can dispute reasoning, not just verdict.

## (c) Capture realities a CV engineer must design for

- **Thin depth of field.** Operators rock focus constantly; expect focus breathing, half-organisms, no single "in-focus" frame. Design for sequences, not stills.
- **Motion is the primary cue.** Flagellates twitch/spin, ciliates glide, amoebae ooze; you often see *particle* motion first. Short clips beat photos.
- **Debris and slide thickness.** Real slides carry mineral grains, root hairs and bubbles; bubbles are undocumented in the guide — treat as a common artefact **[UNVERIFIED]**.
- **Contrast and colour drift dominate quality.** SFI teaches Köhler illumination and "shadowing" as "critical"; phase contrast "fails" for organisms at water's refractive index. Auto-exposure adds colour drift across sessions and phones **[UNVERIFIED]**; normalise before colour-based calls ("pale vs brown" hyphae).
- **Scale is unknown without metadata.** Every cue is relative (thin vs robust hyphae; 1–4 vs 5–10 types); without magnification nothing can be scored.
- **Resolution limits and sampling bias.** A 1 µm bacterium sits at the edge of 400x brightfield (UROS: "difficult to see with light microscopy"); a 200–500 µm frame is tiny and organisms cluster, so report counts with effort, never as absolute abundance.
- **Clip length/resolution.** Teaching videos run 2–30 min (observed 0:38–30:00, most 2–15); assessments are one pass per reading. Camera floor ≥5 MP with smooth video; 1080p phone video is the realistic input **[UNVERIFIED as a norm]**.

## 5. Tools, services, costs, shortfalls

| Offering | Cost | Output / limit |
|---|---|---|
| Soil Food Web School course | **$1,250** (6 × $250); ~$1,000 equipment; 6 months 1:1; needs FC1–FC4 at 90% | Trains a human; no app |
| Soil Foodweb Institute (AU) | **A$1,500 + GST** (3-day) / **A$2,200 + GST** (5-day) | Qualitative assay; "does not give you biomass numbers" |
| Soil Ecology Lab (UK) | **£273** excl. VAT, 1 day, ≤5 seats | Spreadsheet → "automated report at the end" |
| Spring Hill Soil Lab (BC) | **$150**/sample, $95 bulk (5+), $50/h site visit | Biomass, F:B, protozoa, nematodes + interpretation |
| Open-source scopes | ~**$350** avg; Foldscope £1–10; phone attachments ~£237; LW Scientific SFW kit **$2,420** | Brightfield-only, artefact-prone; a kit alone outputs nothing ([review](https://pmc.ncbi.nlm.nih.gov/articles/PMC7619436/)) |
| UTSA AI microscope (proof of concept) | Research, USDA-NRCS funded | Video → frames → neural net → **fungal biomass only**, 100x/400x; device "within two years" ([report](https://www.the-microbiologist.com/news/ai-revives-classic-microscopy-for-on-farm-soil-health-testing/6200.article)) |

**Shortfalls:** cost sits in training, not hardware; no shipping product identifies multiple taxa from a farmer's phone video; the one published ML system handles fungal hyphae alone; assays are lab-specific; mail-in labs add days of latency.
