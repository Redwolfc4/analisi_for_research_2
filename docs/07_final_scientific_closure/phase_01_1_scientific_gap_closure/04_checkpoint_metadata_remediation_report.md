# Task 1.1.3 — Checkpoint-Specific API Metadata Remediation Report

**Status:** `PASS`  
**Evidence:** [`manifests/api_model_metadata_test_results.json`](manifests/api_model_metadata_test_results.json)

---

## 1. Root Cause Fixed

Previously, `backend/api/routers/model.py` checked `if "e9_" in path_lower:` and defaulted to `selected_e9_candidate_by_valid` (`E9_D_synthetic_expansion`), causing other E9 checkpoints (`E9_C_augmentation`, `E9_E_class_balanced`, `E9_control`) to potentially display E9-D metrics.

## 2. Implemented Solution

1. **Centralized Registry:** Created [`backend/api/core/model_registry.json`](../../../backend/api/core/model_registry.json) mapping each `model_id` (`E9_D_synthetic_expansion`, `E9_C_augmentation`, `E9_E_class_balanced`, `E9_control`, `E8_unified_21class_v7`) to its exact:
   - `checkpoint_path` and `checkpoint_sha256`
   - `training_dataset` and `evaluation_dataset`
   - `model_output_classes` (`21`) vs. `evaluated_classes` (`20`) and `unsupported_evaluation_classes` (`["gunkan_nori"]`)
   - Checkpoint-specific `metrics` (or `METRICS_NOT_AVAILABLE` / `CHECKPOINT_EVALUATION_MISMATCH` if an unregistered or mismatched checkpoint is loaded).
2. **Router & Schema Updates:** Updated [`backend/api/routers/model.py`](../../../backend/api/routers/model.py) and [`backend/api/schemas/model_info.py`](../../../backend/api/schemas/model_info.py) so `/api/v1/model/info` resolves metadata strictly by matching the loaded checkpoint's SHA-256 and registry entry.

## 3. Verification

- Automated tests in `backend/tests/test_model_lock_and_metadata.py` and `backend/tests/test_api.py` verified exact SHA-256 matching, per-checkpoint metric isolation, and mismatch flagging (`62` total backend tests passing).

