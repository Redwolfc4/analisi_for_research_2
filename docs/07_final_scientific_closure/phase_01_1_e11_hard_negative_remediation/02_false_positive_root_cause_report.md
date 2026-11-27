# Task 02 — False Positive Root Cause Investigation Report

**Evidence:** [`tables/historical_hard_negative_manifest.csv`](tables/historical_hard_negative_manifest.csv), [`tables/false_positive_analysis.csv`](tables/false_positive_analysis.csv), [`figures/false_positive_contact_sheet.png`](figures/false_positive_contact_sheet.png)

## 1. Six Identified False Positive Cases (`conf >= 0.25`)

| Image | True Sushi Type | E9-D `gunkan_nori` | E10 `gunkan_nori` | E10 Confidence | Object Size (% img) |
|---|---|---:|---:|---:|---|
| `real_0001.jpg` | Marinated Squid Gunkan | `0` | `1` | `76.31%` | `34.6% x 43.6%` |
| `real_0002.jpg` | Shiroebi (White Shrimp) Gunkan | `0` | `1` | `34.45%` | `57.0% x 70.5%` |
| `real_0008.jpg` | Kobashira (Surf Clam) Gunkan | `0` | `1` | `82.58%` | `48.3% x 59.0%` |
| `real_0009.jpg` | Uni (Sea Urchin) Gunkan | `0` | `1` | `87.28%` | `41.5% x 66.1%` |
| `real_0010.jpg` | Ikura (Salmon Roe) Gunkan | `0` | `1` | `47.29%` | `47.0% x 38.4%` |
| `real_0014.jpg` | Spicy Shrimp Gunkan | `0` | `1` | `89.50%` | `41.1% x 69.9%` |

## 2. Root Cause Findings

1. **Nori-Wrapper Shape/Texture Bias & Out-of-Taxonomy Negative Deficit:** E10 was trained with `220` synthetic positive `gunkan_nori` images without out-of-taxonomy topped-gunkan negatives (`uni`, `ikura`, `shiroebi`, `kobashira`, `squid`, `spicy shrimp`), causing E10 to fire on the vertical dark nori collar regardless of topping.
2. **Threshold Tuning Insufficient:** 4 of 6 false positives have high confidence (`76.31%`–`89.50%`), so raising `conf_thresh` alone cannot solve the issue without hurting positive recall.
3. **Protection Policy:** All `15` historical images (`real_0001`..`real_0015`) remain strictly in `test_hard_negative_historical` (evaluation-only, never used for training, Img2Img anchoring, or tuning).

