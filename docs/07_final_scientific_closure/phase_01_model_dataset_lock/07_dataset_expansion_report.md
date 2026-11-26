# 07 — Real & Synthetic Dataset Expansion Report

**Task:** Task 1.6  
**Status:** PARTIAL / QUOTA-LIMITED (`3 ACCEPTED_SYNTHETIC`, further generation `BLOCKED` by HTTP 429)

---

## 1. Real Dataset Acquisition Audit (Subtask 1.6.1)
- Audited local repositories (`backend/extracted/combined21/`, `curated_web_sushi/`, `web_curated_sushi/`).
- `combined21` contains 130 `private_gunkan_nori` and 470 `public_fried_tofu_pouch` (`plain_inari`), which were already merged into `sushi_v6_curated`. No external unverified web images were added.

## 2. Synthetic Pilot Generation & Quality Gate (Subtask 1.6.2 – 1.6.4)
- **Tool:** Antigravity `image-generator` subagent.
- **Generated & Accepted Pilot Images (`SYNTHETIC_GENERATED_IMAGE`, `train` split ONLY):**
  1. `syn_gunkan_nori_01.jpg` — Photorealistic plain `gunkan_nori` on black ceramic plate (`ACCEPTED_SYNTHETIC`).
  2. `syn_plain_inari_02.jpg` — Photorealistic 30-degree `plain_inari` on textured black plate (`ACCEPTED_SYNTHETIC`).
  3. `syn_plain_inari_03.jpg` — Top-down `plain_inari` + `kappa_maki` on grey plate (`ACCEPTED_SYNTHETIC`).
- **Quota Blocker (Honest Disclosure):** Subsequent generation requests hit `RESOURCE_EXHAUSTED (HTTP 429: image generation quota exceeded)`. Per Section 5 rules, no images were fabricated; expansion proceeded using the 3 verified synthetic pilot images + controlled `train`-only augmentation.
- **Strict Isolation:** Zero synthetic images were placed in `valid` or `test_internal`.

## 3. Evidence Artifacts
- `tables/synthetic_generation_manifest.csv`
- `tables/synthetic_quality_gate.csv`
- `figures/synthetic_pilot_contact_sheet.png`

