# Task 08 — Sushi v9 Dataset Preparation & Leakage Audit Report

**Dataset Path:** `backend/data/sushi_v9_hard_negative_curated/`

| Split | Images | Provenance |
|---|---:|---|
| `train` | `3,231` | `sushi_v8` (`3,021`) + `210` `SYNTHETIC_HARD_NEGATIVE` |
| `valid` | `549` | Historical real `valid` (untouched) |
| `test_internal` | `484` | Historical real `test_internal` (untouched) |
| `hard_negative_dev` | `6` | Real CC photos (untouched by training) |
| `test_hard_negative_historical` | `15` | Real CC photos (protected diagnostic benchmark) |
| `test_hard_negative_fresh` | `6` | Real CC photos (frozen before training via `fresh_test_lock_manifest.json`) |
| `test_external_gunkan_nori` | `0` | `BLOCKED` |

- **Leakage Audit (`manifests/data_leakage_audit.json`):** `PASS` (`0` synthetic images in eval splits, `0` SHA-256 or `dhash` overlaps).

