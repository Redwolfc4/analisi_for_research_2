# Task 10 — Comparative Evaluation (E9-D vs E10 vs E11-Control vs E11-B)

**Evidence:** `manifests/evaluation_summary.json`, `tables/ablation_study.csv`, `tables/hard_negative_evaluation.csv`, `tables/class_regression_report.csv`, `evaluation_figures/e9d_e10_e11_comparison.png`

## 1. Overall & `gunkan_nori` Performance

| Model | Valid mAP50 | Valid F1 | `gunkan_nori` Valid AP50 | `gunkan_nori` Valid Recall | Test Internal mAP50 | Test Internal F1 | Canonical Anchors (of 5) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `E9-D` | `93.63%` | `90.59%` | `99.16%` | `97.06%` | `97.00%` | `93.18%` | `0 / 5` |
| `E10` | `93.58%` | `91.18%` | `98.27%` | `94.12%` | `96.95%` | `94.76%` | `5 / 5` |
| `E11-Control` | `92.76%` | `90.19%` | `98.06%` | `94.12%` | `97.12%` | `95.03%` | `5 / 5` |
| `E11-B` | `92.68%` | `90.54%` | `96.82%` | `87.89%` | `96.83%` | `94.55%` | `5 / 5` |

## 2. Hard-Negative Rejection Results (`conf >= 0.25`)

| Model | `hard_negative_dev` (6) | `test_hard_negative_historical` (15) | `test_hard_negative_fresh` (6) |
|---|---|---|---|
| `E9-D` | `0/6` (`0%` FPR) | `0/15` (`0%` FPR) | `0/6` (`0%` FPR) |
| `E10` | `1/6` (`16.67%` FPR) | `6/15` (`40.0%` FPR) | `3/6` (`50.0%` FPR, 4 boxes) |
| `E11-Control` | `1/6` (`16.67%` FPR) | `6/15` (`40.0%` FPR) | `3/6` (`50.0%` FPR, 5 boxes) |
| `E11-B` | **`0/6` (`0%` FPR)** | `6/15` (`40.0%` FPR) | `3/6` (`50.0%` FPR, 4 boxes) |

## 3. Honest Negative-Result Interpretation

While `E11-B` eliminated the `hard_negative_dev` false positive (`1/6 -> 0/6`) and preserved `5/5` canonical empty `gunkan_nori` detection, the `210` synthetic Img2Img hard negatives did **not** reduce false positives on real-world `historical` (`6/15`) or `fresh` (`3/6`) topped-gunkan photographs, while introducing a `-0.90%` `valid mAP50` and `-6.23%` `gunkan_nori` `valid` recall drop. This demonstrates a synthetic-to-real domain gap for out-of-taxonomy topped gunkans.

