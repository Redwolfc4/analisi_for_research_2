# Task 1.1.4 — Scientific Model Locking Remediation Report

**Status:** `PASS`  
**Evidence:** [`manifests/model_lock_verification.json`](manifests/model_lock_verification.json)

---

## 1. Root Cause Fixed

Previously, `backend/api/core/config.py` defaulted to `E8_unified_21class_v7` and included silent fallback loops down to E2 if a checkpoint was missing, risking silent model substitution in scientific inference.

## 2. Implemented Solution

1. **Strict Lock Mode:** Updated [`backend/api/core/config.py`](../../../backend/api/core/config.py), [`backend/api/main.py`](../../../backend/api/main.py), [`backend/.env`](../../../backend/.env), and [`backend/.env.example`](../../../backend/.env.example) to set:
   - `SUSHI_MODEL_LOCK_MODE=strict`
   - `SUSHI_ACTIVE_MODEL_ID=E9_D_synthetic_expansion`
2. **No Silent Fallback:** `validate_model_lock()` verifies that the active model ID exists in `model_registry.json`, that the checkpoint file exists on disk, and that its SHA-256 matches the registered hash (`fbf41cd7a560b19ac44d125aebac0fc7581bb882e4c33ae92b7cd0acf6d615e8`). In `strict` mode, missing or mismatched checkpoints raise an explicit startup/validation error instead of falling back to E8–E2.

## 3. Verification

- Verified via `backend/tests/test_model_lock_and_metadata.py` and full backend suite (`62/62` tests passing).

