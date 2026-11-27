# Task 11 — Inference Calibration & Calorie Impact Report

**Evidence:** `tables/threshold_development_results.csv`, `tables/false_positive_calorie_impact.csv`

- **Threshold Calibration (`hard_negative_dev` only):** Raising `conf_thresh` from `0.25` to `0.30` eliminated `E10`'s single dev FP (`max_fp_conf = 0.2727` -> `0/6` FP at `0.30`), whereas `E11-B` already had `0/6` FP at `0.25`. However, on real `historical` (`max_fp_conf = 0.895`) and `fresh` (`max_fp_conf = 0.8825`) sets, high-confidence out-of-taxonomy FPs persist for both `E10` and `E11-B`.
- **Calorie-Relevant FP Impact (`33.61 kcal` per `gunkan_nori` from `usda_verified_nutrition_reference_v4.csv`):**
  - `test_hard_negative_historical` (`6` FP boxes): `+201.66 kcal` theoretical recipe overestimation across 15 negative plates (`E10` & `E11-B`).
  - `test_hard_negative_fresh` (`4` FP boxes): `+134.44 kcal` theoretical recipe overestimation across 6 negative plates (`E10` & `E11-B`).

