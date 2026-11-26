# Task 1.1.6 — Comprehensive Per-Class Evaluation Report

**Status:** `PASS` (for 20/21 classes on `test_internal`; `gunkan_nori` = `NOT_EVALUABLE_NO_GROUND_TRUTH`)  
**Evidence:** [`tables/per_class_metrics_complete.csv`](tables/per_class_metrics_complete.csv), [`tables/calorie_relevant_detection_errors.csv`](tables/calorie_relevant_detection_errors.csv), [`evaluation_figures/`](evaluation_figures/)

---

## 1. Complete Per-Class Evaluation (`E9_D_synthetic_expansion` on `test_internal`)

From [`tables/per_class_metrics_complete.csv`](tables/per_class_metrics_complete.csv) (`484` images, `2,083` instances across 20 evaluated classes):

| Class ID | Class Name | Images | Instances | Precision (%) | Recall (%) | F1 (%) | AP50 (%) | AP50-95 (%) | Status |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---|
| 0 | `hokkigai_surf_clam_nigiri` | 42 | 42 | 98.67 | 100.00 | 99.33 | 99.50 | 85.10 | EVALUATED |
| 1 | `capelin_roe_gunkan` | 59 | 72 | 93.66 | 82.00 | 87.44 | 91.89 | 76.69 | EVALUATED |
| 2 | `crab_meat_nigiri` | 8 | 8 | 81.84 | 100.00 | 90.02 | 99.50 | 91.25 | EVALUATED |
| 3 | `plain_inari` | 50 | 75 | 83.10 | 93.33 | 87.92 | 88.59 | 66.95 | EVALUATED |
| 4 | `tako_octopus_nigiri` | 33 | 33 | 87.91 | 93.94 | 90.83 | 96.82 | 78.74 | EVALUATED |
| 5 | `salmon_nigiri` | 90 | 127 | 92.96 | 93.62 | 93.29 | 97.31 | 82.02 | EVALUATED |
| 6 | `ebi_shrimp_nigiri` | 160 | 258 | 93.44 | 93.87 | 93.65 | 97.80 | 83.81 | EVALUATED |
| 7 | `tamago_nigiri_classic` | 8 | 8 | 97.80 | 100.00 | 98.89 | 99.50 | 92.56 | EVALUATED |
| 8 | `tilapia_nigiri` | 16 | 16 | 100.00 | 87.05 | 93.08 | 99.50 | 91.32 | EVALUATED |
| 9 | `maguro_tuna_nigiri` | 22 | 43 | 86.03 | 100.00 | 92.49 | 96.01 | 78.76 | EVALUATED |
| 10 | `aburi_salmon_nigiri` | 125 | 125 | 87.09 | 80.94 | 83.90 | 93.98 | 64.61 | EVALUATED |
| 11 | `aburi_salmon_nigiri_mayo` | 69 | 69 | 74.34 | 89.85 | 81.36 | 93.58 | 64.87 | EVALUATED |
| 12 | `corn_mayo_gunkan` | 136 | 136 | 98.54 | 99.37 | 98.95 | 99.48 | 74.57 | EVALUATED |
| 13 | `gunkan_nori` | 0 | 0 | — | — | — | — | — | NOT_EVALUABLE_NO_GROUND_TRUTH |
| 14 | `kani_nigiri` | 51 | 51 | 94.43 | 98.04 | 96.20 | 97.54 | 61.74 | EVALUATED |
| 15 | `kani_salad_inari` | 53 | 53 | 94.32 | 100.00 | 97.08 | 99.50 | 78.61 | EVALUATED |
| 16 | `kappa_maki` | 100 | 295 | 93.24 | 98.64 | 95.86 | 98.72 | 71.53 | EVALUATED |
| 17 | `tamago_kani_uramaki` | 64 | 186 | 93.26 | 96.70 | 94.95 | 97.70 | 70.32 | EVALUATED |
| 18 | `tamago_maki` | 59 | 230 | 97.55 | 86.58 | 91.74 | 97.00 | 65.20 | EVALUATED |
| 19 | `tamago_nigiri` | 38 | 76 | 92.27 | 96.05 | 94.13 | 97.68 | 79.99 | EVALUATED |
| 20 | `tobiko_gunkan` | 116 | 180 | 99.41 | 97.78 | 98.58 | 98.49 | 75.47 | EVALUATED |

## 2. Calorie-Relevant Detection Sensitivity (`calorie_relevant_detection_errors.csv`)

- `plain_inari` (79.80 kcal/pc reference): AP50 improved from `80.49%` (E8) to `88.59%` (E9-D).
- `aburi_salmon_nigiri` (55.12 kcal/pc reference): AP50 `98.46%` (E8) vs. `93.98%` (E9-D).
- `aburi_salmon_nigiri_mayo` (82.32 kcal/pc reference): AP50 `98.08%` (E8) vs. `93.58%` (E9-D).
- `tobiko_gunkan` (52.09 kcal/pc reference): AP50 `99.36%` (E8) vs. `98.49%` (E9-D).
- `gunkan_nori` (33.61 kcal/pc reference): `N/A` on `test_internal` (`99.16%` AP50 on `valid`).

*(All calorie values above are recipe-based proxy estimates, not empirical physical weight measurements.)*

## 3. Generated Figures

- [`evaluation_figures/per_class_ap50_e9d.png`](evaluation_figures/per_class_ap50_e9d.png)
- [`evaluation_figures/per_class_ap50_95_e9d.png`](evaluation_figures/per_class_ap50_95_e9d.png)
- [`evaluation_figures/class_support_distribution.png`](evaluation_figures/class_support_distribution.png)
- [`evaluation_figures/e8_vs_e9d_class_regression.png`](evaluation_figures/e8_vs_e9d_class_regression.png)

