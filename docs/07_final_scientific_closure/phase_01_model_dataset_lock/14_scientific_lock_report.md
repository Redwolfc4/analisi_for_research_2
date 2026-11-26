# 14 — Scientific Lock & Reproducibility Report

**Task:** Task 1.13  
**Locked Model:** `backend/runs/sushi/E9_D_synthetic_expansion/weights/best.pt`  
**Locked Dataset:** `backend/data/sushi_v7_remediated/`  

---

## 1. Locked Research Claims (Allowed vs. Prohibited)
- **Allowed Claims:**
  - Clean-lineage `YOLOv8n` trained on leakage-remediated `sushi_v7_remediated` achieves `97.00%` (`E9-D`) to `97.47%` (`E9-C`) `mAP@50` on the 484-image `test_internal` split and `99.16%`–`99.36%` `gunkan_nori` AP50 on the 549-image `valid` split.
  - Visual & label audit proved that the historical `0.0%` `gunkan_nori` score on `test_internal` was caused by 14 mislabeled `tobiko_gunkan` ground-truth boxes.
- **Prohibited Claims:**
  - Do NOT claim session-independent external generalization (private frames stem from one video session `WIN_20260701`).
  - Do NOT claim physical weight validation (deferred to Phase 2).
  - Do NOT present synthetic pilot images as real camera captures.

## 2. Evidence Artifacts
- `manifests/scientific_lock_manifest.json`
- `manifests/model_rollback_manifest.json`
- `manifests/regression_validation_report.json`

