# 04 — Data Leakage Investigation & Remediation Report

**Task:** Task 1.3  
**Status:** PASS (Leakage Identified & Remediated in `backend/data/sushi_v7_remediated/`)

---

## 1. Leakage Findings on Original `sushi_v6_curated`
- **Finding ID:** `LEAK-01` (Severity: High) — **Exact Duplicates (`train` vs `valid`):** 3 identical hard-negative images (`neg_platter_left_plate`, `neg_platter_right_plate_leaf`, `neg_platter_wood_table`) appeared in both `train` (`_0.jpg`) and `valid` (`_1.jpg`), verified by both `FILE_SHA256` and `PIXEL_SHA256`.
- **Finding ID:** `LEAK-02` (Severity: High) — **Near-Duplicates (`train` vs `valid`):** 7 augmented variants (`tight_kani_black_plate_var_*` and `user_platter_9piece_tight_var_*`) shared `dHash Hamming <= 4` across `train` and `valid`.
- **Finding ID:** `LEAK-03` (Severity: High) — **Temporal Overlap (`WIN_20260701_13_58_36_Pro` & `public__IMG`):**
  - `WIN_20260701`: 731 train, 144 valid, 137 test_internal frames, with minimum cross-split frame distance of **9 frames** (36 train+valid images within ≤20 frames of `test_internal`).
  - Note: Because Private11 originates from a single video capture session (`WIN_20260701`), **session-independent validation is NOT claimed** for private frames.

## 2. Remediation Actions (`sushi_v7_remediated`)
1. Excluded the 3 exact duplicates and 2 near-duplicate base images from `valid` (kept in `train`).
2. Applied a **20-frame purged temporal buffer** around all `test_internal` `WIN_20260701` frames (`344..435`), and a **5-frame buffer** between `train` and `valid` `WIN_20260701` frames.
3. Re-verified post-remediation leakage:
   - Exact duplicates cross-split: **3 → 0**
   - Near-duplicates cross-split (`dHash <= 4`): **7 → 0**
   - `WIN_20260701` frames within 20 frames of `test_internal`: **36 → 0**

## 3. Evidence Artifacts
- `tables/exact_duplicate_pairs.csv`
- `tables/near_duplicate_candidates.csv`
- `tables/temporal_overlap_report.csv`
- `tables/dataset_split_remediation_manifest.csv`
- `manifests/group_overlap_summary.json`
- `manifests/leakage_before_after_comparison.json`

