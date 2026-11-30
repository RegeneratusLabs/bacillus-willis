# Sources gathered for the plan — 2026-11-27

Key URLs behind `PLAN.md`. Raw fetched text is in this directory (`*.txt`, `*.pdf`).

## The method

- Mikroliv / Økologisk Landsforening, *Do-It-Yourself Guide for Microscopy of Agricultural Soil*
  (2020) — https://www.mikroliv.no/Microscope%20guide%20-%20English.pdf
  (local: `mikroliv.pdf`, `mikroliv.txt`) — 5 g : 145 g soil:water, shake 5 min, rest 2 days,
  400× routine, 500 µm field, three-stage succession rubric.
- Mikroliv older copy — https://old.okologi.dk/media/2791803/microscope-guide-english.pdf
- UROS / mikroBIOMIK soil microscopy zine — https://archive.org/download/UROS-soil-microscopy-guide/Soil_Micro_Zine_En_print_text.pdf
  (local: `uros.pdf`, `uros.txt`) — replicate discipline: ≥3 samples per plot, identical prep.

## Soil Food Web practice

- Soil Foodweb Institute (AU) course description — https://www.soilfoodweb.com.au/images/advanced__intermediate_small_microscope_courseupdated14-12-16.pdf
  (local: `sfw_au.pdf`, `sfw_au.txt`) — "You cannot ID the cells you see to the species level.
  Often not even to genus."
- SFI assay descriptions — http://soilfoodweb.com.au/images/assay_descriptions_updated_25-11-16.pdf
  — four-band excellent/good/adequate/poor qualitative scan.
- Earthfort FAQ — https://earthfort.com/faq — epifluorescence for active cells; MPN for protozoa;
  Baermann for nematodes.
- Spring Hill Soil Lab — https://springhillsoil-lab.ca/soil-analysis/ — commercial report contents
  and pricing.
- Example commercial report (Soil Terroir) — https://soilterroir.com/wp-content/uploads/2021/12/Results_2021-11-30.pdf
- Soil Ecology Lab example report — http://soilecologylab.co.uk/wp-content/uploads/2021/06/example-of-biology-compost-report.pdf
  (local: `example-report.pdf`) — F:B bands, per-view counts at 400×, precision language.
- Danish ICROFS/Økologisk Landsforening reproducibility report —
  https://icoel.dk/media/vxnhmavp/rapport-om-nye-analysemetoder.pdf
  — two consultants + PLFA on the same samples; inter-lab disagreement; no method recommended as
  decision support.
- Ingham USDA 1995 — https://www.fs.usda.gov/r6/icbemp/science/ingham.pdf
- Harvey Nuffield 2007 — https://www.nuffieldscholar.org/sites/default/files/reports/2007_AU_Dr-Catherine-Harvey_Biological-Farming-A-Practical-Guide.pdf
- Wang 2019, method dependence of F:B — https://doi.org/10.1016/j.actao.2018.10.003

## Datasets (all checked accessible 2026-11-27)

- Central Texas Soil Fungi 2025 — https://ieee-dataport.org/documents/central-texas-soil-fungi-segmentation-2025
- Turfgrass nematodes — https://agdatacommons.nal.usda.gov/articles/dataset/27244674
- MD-AS-2025 — https://zenodo.org/records/15210103 (activated sludge, **not soil**)
- TU_MyCo-Vision — https://zenodo.org/records/16274901 (lab fungi, **not soil**)
- Peat testate amoebae — https://zenodo.org/records/14609759
- EMDS-7 — https://figshare.com/articles/dataset/EMDS-7_DataSet/16869571
- SinfNet — https://zenodo.org/records/14991205
- MicrobeTracker YOLO_TD — https://universe.roboflow.com/microbetracker/yolo_td-2

## Models

- MiniCPM-V 4.7 1B — https://huggingface.co/openbmb/MiniCPM-V-4.7-1B
- MiniCPM-V 4.7 35B-A3B — https://huggingface.co/openbmb/MiniCPM-V-4.7-35B-A3B
- MiniCPM5-2B — https://huggingface.co/openbmb/MiniCPM5-2B
- AgentCPM-Report — https://huggingface.co/openbmb/AgentCPM-Report
- VisRAG-Ret — https://huggingface.co/openbmb/VisRAG-Ret
- MiniCPM-V CookBook — https://github.com/OpenSQZ/MiniCPM-V-CookBook
- ms-swift MiniCPM-V 4.7 support — https://github.com/modelscope/ms-swift/pulls/10338

## Decision layer

- Jev on OpenRouter — https://openrouter.ai/docs/guides/community/jev (1.14; Choice/Noul/Score/Box;
  text + images; ~$0.042/1M input tokens, output free)
- TypeSafe docs — https://docs.typesafe.ai/introduction
- Simon Willison's Jev notes — https://simonwillison.net/tags/jev/
- Local Jev-style 0.8B (Apache-2.0, CPU) — https://huggingface.co/chaoliangUNSW/Jev-Style-0.8B-Decision-v3

## Auto-labelling

- DeepSeek V4.1-Flash release — https://api-docs.deepseek.com/news/news260910/
- DeepSeek vision guide — https://api-docs.deepseek.com/guides/vision (≤1,024 tokens/image)
- DeepSeek pricing — https://api-docs.deepseek.com/quick_start/pricing

## Prior art

- UTSA / USDA-NRCS AI microscope (fungal biomass only) —
  https://www.the-microbiologist.com/news/ai-revives-classic-microscopy-for-on-farm-soil-health-testing/6200.article
