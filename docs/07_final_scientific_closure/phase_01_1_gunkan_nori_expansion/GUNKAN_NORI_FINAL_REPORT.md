# GUNKAN NORI EXPANSION, E10 TRAINING & FINAL VALIDATION — FINAL REPORT

**Project:** *Evaluation of YOLOv8-Based Sushi Detection and Sensitivity Analysis of Recipe-Based Calorie Estimation* (Jurnal JOUTICA)  
**Final Decision:** **`CONDITIONAL PASS`**  
**Active Locked Model:** `E10_gunkan_nori_expansion` (`c581bfbc05a7b9adaa022988229c9fa64b08db45dce08c904e59e9c7b4614202`)  
**Dataset Version:** `backend/data/sushi_v8_gunkan_nori_expanded/` (`3,021` train / `549` valid / `484` test_internal)

---

## 1. Quantitative Acquisition, QC & Dataset Summary

| Metric | Count |
|---|---:|
| Public API candidates inspected (Openverse + Wikimedia) | `159` |
| Real CC/PD images downloaded & decoded | `16` |
| Real CC/PD images accepted as hard negatives / mixed sushi | `15` |
| Real images rejected (`real_0016` non-sushi) | `1` |
| Real empty `gunkan_nori` images found | `0` |
| Synthetic candidates generated (local SD `Lykon/dreamshaper-8` Img2Img) | `220` |
| Synthetic images accepted (`ACCEPTED_SYNTHETIC`) | `220` |
| Synthetic images rejected | `0` |
| Total additional training images | **`220`** (target `>= 200` met) |
| Total `valid` / `test_internal` images | `549` / `484` (untouched) |
| Real independent `test_external_gunkan_nori` | `0` (**`BLOCKED`**) |

## 2. E9-D vs. E10 Evaluation Summary

| Split | Metric | E9-D | E10 | Delta |
|---|---|---:|---:|---:|
| `valid` (`549` imgs) | Precision | `85.93%` | `86.88%` | `+0.95%` |
| `valid` (`549` imgs) | Recall | `95.79%` | `95.92%` | `+0.13%` |
| `valid` (`549` imgs) | F1 | `90.59%` | `91.18%` | `+0.59%` |
| `valid` (`549` imgs) | mAP50 | `93.63%` | `93.58%` | `-0.05%` |
| `valid` (`549` imgs) | mAP50-95 | `76.65%` | `76.99%` | `+0.34%` |
| `valid` (`34` inst) | `gunkan_nori` AP50 | `99.16%` | `98.27%` | `-0.89%` |
| `test_internal` (`484` imgs, 20 cls) | Precision | `91.99%` | `94.79%` | `+2.80%` |
| `test_internal` (`484` imgs, 20 cls) | Recall | `94.39%` | `94.72%` | `+0.33%` |
| `test_internal` (`484` imgs, 20 cls) | F1 | `93.18%` | `94.76%` | `+1.58%` |
| `test_internal` (`484` imgs, 20 cls) | mAP50 | `97.00%` | `96.95%` | `-0.05%` |
| `test_internal` (`484` imgs, 20 cls) | mAP50-95 | `76.71%` | `76.38%` | `-0.33%` |
| Canonical empty `gunkan_nori` (4 refs, 5 inst) | Detected (`conf>=0.25`) | `0 / 5` (`0%`) | `5 / 5` (`100%`) | `+100%` |
| Real CC hard negatives (15 imgs) | `gunkan_nori` FPs | `0` | `6` | `+6` (out-of-dist topped gunkan) |

## 3. Remaining Blocker & Scientific Decision

- **Remaining Blocker:** `test_external_gunkan_nori` remains **`BLOCKED`** (`0` unused real-world empty `gunkan_nori` photographs available without human camera capture).
- **Decision:** **`CONDITIONAL PASS`** — `E10_gunkan_nori_expansion` is promoted and locked as active model with full rollback to `E9_D_synthetic_expansion`, pending real independent `gunkan_nori` capture in Phase 2.

## 4. Deliverable Index

- [`01_preflight_report.md`](01_preflight_report.md) .. [`12_independent_reaudit_report.md`](12_independent_reaudit_report.md)
- [`GUNKAN_NORI_QUALITY_GATE.md`](GUNKAN_NORI_QUALITY_GATE.md) (QG-01..QG-50)
- [`canonical_annotation_guideline.md`](canonical_annotation_guideline.md)
- [`model_selection_decision.md`](model_selection_decision.md)

