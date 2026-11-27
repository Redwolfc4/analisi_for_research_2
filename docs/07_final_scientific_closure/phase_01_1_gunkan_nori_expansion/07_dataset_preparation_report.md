# Task 07 — Dataset Preparation & Leakage Audit Report

**Dataset Path:** `backend/data/sushi_v8_gunkan_nori_expanded/`  
**Evidence:** `tables/class_distribution_before_after.csv`, `manifests/data_leakage_audit.json`

## 1. Split Summary

| Split | `sushi_v7_syn` | `sushi_v8_gunkan_nori_expanded` | Delta |
|---|---:|---:|---:|
| `train` | `2,801` | `3,021` | `+220` (`ACCEPTED_SYNTHETIC` only) |
| `valid` | `549` | `549` | `0` (untouched) |
| `test_internal` | `484` | `484` | `0` (untouched) |
| `test_external_gunkan_nori` | — | `0` (`BLOCKED`) | No synthetic substitution |

## 2. Leakage Audit (`PASS`)

- `synthetic_in_valid`: `0`
- `synthetic_in_test_internal`: `0`
- `exact_sha256_overlap_new_vs_eval`: `0`
- `perceptual_dhash_overlap_new_vs_eval`: `0`

