# Task 11 — Final Model Integration Report

**Status:** `PASS`  
**Active Locked Model:** `E10_gunkan_nori_expansion` (`c581bfbc05a7b9adaa022988229c9fa64b08db45dce08c904e59e9c7b4614202`)  
**Rollback Model:** `E9_D_synthetic_expansion` (`fbf41cd7a560b19ac44d125aebac0fc7581bb882e4c33ae92b7cd0acf6d615e8`)

## 1. Updated Configuration & Registry

- [`backend/api/core/model_registry.json`](../../../backend/api/core/model_registry.json): bumped to `1.2.0`, added `E10_gunkan_nori_expansion` with SHA-256, `sushi_v8_gunkan_nori_expanded`, `model_output_classes: 21`, `evaluated_classes: 20`, `unsupported_evaluation_classes: ["gunkan_nori"]`, and `evaluation_summary_api.json`.
- [`backend/.env`](../../../backend/.env): updated `SUSHI_ACTIVE_MODEL_ID=E10_gunkan_nori_expansion`, `SUSHI_MODEL_EPOCHS=30`, `SUSHI_MODEL_PATH=backend/runs/sushi/E10_gunkan_nori_expansion/weights/best.pt`, `SUSHI_MODEL_LOCK_MODE=strict`.
- **Manifests:** [`manifests/scientific_lock_manifest_updated.json`](manifests/scientific_lock_manifest_updated.json), [`manifests/model_rollback_manifest.json`](manifests/model_rollback_manifest.json).

## 2. Application Regression Verification

- **Backend (`execution_logs/backend_regression.log`):** `62` tests (`test_api.py`, `test_model_lock_and_metadata.py`, `test_baseline_calorie_5e.py`, `test_portion.py`, `test_quality_gate_5c1.py`, etc.).
- **Frontend (`execution_logs/frontend_regression.log`):** `tsc --noEmit`, `eslint src/`, `vitest run` (`8` files / `48` tests passed), `next build` (`9` static routes compiled).

