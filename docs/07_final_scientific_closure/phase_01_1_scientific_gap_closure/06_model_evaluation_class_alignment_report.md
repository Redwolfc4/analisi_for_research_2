# Task 1.1.5 — Model Output Classes vs. Evaluated Classes Alignment Report

**Status:** `PASS`  
**Evidence:** [`tables/evaluation_class_support.csv`](tables/evaluation_class_support.csv), [`manifests/scientific_lock_manifest_v2.json`](manifests/scientific_lock_manifest_v2.json)

---

## 1. Separation of Class Counts

To prevent scientific ambiguity between model architecture capacity and empirical test coverage, metadata and reports now explicitly separate:

- **`model_output_classes`:** **`21`** (all Unified21 classes trained in `E9_D_synthetic_expansion`)
- **`evaluated_classes` on `sushi_v7_remediated/test_internal`:** **`20`**
- **`unsupported_evaluation_classes` on `test_internal`:** **`["gunkan_nori"]`** (Class ID `13`, `0` images / `0` instances, status: `NOT_EVALUABLE_NO_GROUND_TRUTH`)

## 2. `gunkan_nori` Coverage Summary

- **`sushi_v7_remediated/valid`:** `34` images, `34` instances — `E9_D_synthetic_expansion` AP50 = **`99.16%`**.
- **`sushi_v7_remediated/test_internal`:** `0` images, `0` instances — **`NOT_EVALUABLE_NO_GROUND_TRUTH`**.

## 3. API & Manifest Enforcement

Both `/api/v1/model/info` (`model_registry.json`) and `scientific_lock_manifest_v2.json` report `model_output_classes: 21` alongside `evaluated_classes_internal_test: 20` and `unsupported_classes_internal_test: ["gunkan_nori"]`.

