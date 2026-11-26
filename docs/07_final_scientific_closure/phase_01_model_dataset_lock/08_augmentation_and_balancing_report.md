# 08 — Data Augmentation & Class Balancing Report

**Task:** Task 1.7  
**Status:** PASS  

---

## 1. Controlled Augmentation Strategy (`train` Split Only)
- **Transformations Applied:** Horizontal flip (`hflip`), controlled HSV brightness (`bright_up` ×1.15, `bright_down` ×0.85), mild Gaussian blur + contrast (`blur_contrast`), with exact bounding-box coordinate synchronization.
- **Target Minority Classes:** `gunkan_nori` (13), `tamago_nigiri_classic` (7), `aburi_salmon_nigiri_mayo` (11), `maguro_tuna_nigiri` (9).
- **Zero Split Leakage:** All augmented & oversampled derivatives were generated strictly inside `train/` folders (`sushi_v7_aug`, `sushi_v7_syn`, `sushi_v7_bal`), leaving `valid/` (549 real images) and `test_internal/` (484 real images) 100% untouched.

## 2. Class Balance Before vs. After
- `gunkan_nori` (`train` objects): **82** (`v7_remediated`) → **328** (`v7_aug`) → **334** (`v7_syn`) → **498** (`v7_bal`).
- `tamago_nigiri_classic` (`train` objects): **18** (`v7_remediated`) → **72** (`v7_aug`) → **72** (`v7_syn`) → **108** (`v7_bal`).

## 3. Evidence Artifacts
- `tables/class_balance_before_after.csv`

