# Task 04 — Synthetic Image Generation Report

**Date:** 2026-11-27  
**Target Additional Training Images:** `200` (`Required Synthetic = max(0, 200 - 0) = 200`)  
**Actual Generated:** `220` (`syn_gn_0001.jpg`..`syn_gn_0220.jpg`) + `3` Antigravity `image-generator` pilot images (`syn_pilot_01`..`03`)

## 1. Tooling & HTTP 429 Pivot

1. **Antigravity `image-generator` Subagent:** Generated `3` high-resolution pilot images (`syn_pilot_01.jpg`..`03.jpg`) before hitting `RESOURCE_EXHAUSTED (code 429): quota reset after 4h59m11s`.
2. **Local Stable Diffusion (`Lykon/dreamshaper-8` on RTX 3080):**
   - Text-to-image pilot (`12` images in `synthetic_pilot_sd_sheet.png`) failed semantic check (`gunkan_nori` shape drifted to maki rolls).
   - Switched to **Geometric Augmentation + `StableDiffusionImg2ImgPipeline`** (`strength=0.38..0.48`, `guidance_scale=7.5`, `20` steps) anchored on the 4 verified canonical references (`media_1795749771255_3069c31a.png` + `syn_pilot_01`..`03`).
   - Verified visually in `figures/syn_clean_sample_20.png`: photorealistic rice/nori textures, varied lighting/plates/angles, zero copy-paste artifacts, exact bounding box alignment.

## 2. Provenance & Domain Limitation

- All `220` images are tagged `SYNTHETIC_GENERATED_IMAGE` in `manifests/synthetic_generation_manifest.csv` with exact seeds (`7000..7219`), prompts (`generation_prompt_registry.json`), and SHA-256 hashes.
- **Disclosed Limitation:** Because `0` real empty `gunkan_nori` photos were available in public CC repositories, all `220` additional `gunkan_nori` training images are synthetic (synthetic-to-real domain gap disclosed).

