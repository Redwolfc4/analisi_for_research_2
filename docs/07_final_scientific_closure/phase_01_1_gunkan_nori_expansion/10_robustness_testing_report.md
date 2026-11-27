# Task 10 — Robustness, Hard-Negative & Anti-Double Counting Report

**Evidence:** `tables/robustness_test_cases.csv`, `manifests/anti_double_counting_results.json`

1. **Canonical Empty `gunkan_nori` Anchor Check (4 images, 5 instances, `conf=0.25`):**
   - `E9-D`: **`0 / 5`** (`0%`)
   - `E10`: **`5 / 5`** (`100%`)
   - *(Note: These 4 images were used as Img2Img anchors for E10's synthetic training set, so this is a canonical capability check, NOT an independent real test set.)*
2. **Real CC Topped-Gunkan Hard Negatives (`15` images, `real_0001`..`real_0015`):**
   - `E9-D`: `0` `gunkan_nori` false positives.
   - `E10`: `6` `gunkan_nori` false positives on out-of-distribution topped gunkans (`uni`, `ikura`, `siroebi`, `kobashira`, `marinated squid`, `spicy shrimp`); `9/15` clean.
3. **Anti-Double Counting (`CalorieEstimationService`):** `PASS` (`3` overlapping detections -> `2` counted pieces).

