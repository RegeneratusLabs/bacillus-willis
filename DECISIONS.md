# Decisions — sign-off sheet

**Plan version:** 2026-11-27 · **Status:** answered by Josh, 2026-11-27

| # | Decision | Answer |
|---|---|---|
| D1 | **Decision model** | **Model-agnostic behind a JSON schema.** Default is **MiniCPM5-2B** (shares weights with the report model, so one 2B model in RAM); a calibrated small scorer is the statistical backbone; Jev or a non-MiniCPM model can take the adjudicator slot if evaluation says it is better. Jev remains optional, not required. |
| D2 | **Reference library source** | All on the **MY_PASSPORT** drive. Drive is mounted at `/media/josh/MY_PASSPORT`. |
| D3 | **Who names the stage bands** | **Public knowledge is enough** — the published framework plus the team's own reading. No external expert required. The second-labeller agreement check stays as validation, not as a gate on recruiting. |
| D4 | **IP stance on corpus-trained weights** | **Approved.** Research project, no price target, open and transparent about data provenance. YouTube-trained weights are acceptable. |
| D5 | **First shipping hardware tier** | **OptiPlex-class CPU**: i5, 16 GB RAM, no GPU. That is the shipping bar. GPU tiers are optional extras. |
| D6 | **Stage-micrometer calibration** | **Out of scope for now.** Revisit after v1. |

## Sign-off

- Plan accepted as written: ☐
- **Plan accepted with the changes recorded above: ☑**
- Not accepted: ☐

Signed: Josh (in conversation, 2026-11-27)

## Consequences recorded in the plan

1. **No Jev dependency.** Default pipeline is MiniCPM-V → MiniCPM5-2B (decision) → MiniCPM5-2B
   (report), all offline. The decision layer is swappable behind `spec/decision.schema.json`, so
   a better model can replace it without touching the rest.
2. **Decision labels come from the rubric and the reference library**, not from a third-party
   API. The deterministic scorer produces the targets; the model learns to adjudicate them.
3. **The corpus may be used for shipped weights.** Provenance and licence are recorded per clip
   and documented in the data card; no price target, no commercial claim.
4. **CPU-only is the shipping target**, so the 1B perception model and the 2B decision/report
   model are the product. The 35B teacher and AgentCPM-Report are build-time/optional only.
5. **The reference library lives on the Passport drive**, under
   `/media/josh/MY_PASSPORT/bacillus-references/` (created when capture starts).
