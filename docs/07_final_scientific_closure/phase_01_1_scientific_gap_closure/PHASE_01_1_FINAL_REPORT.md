# PHASE 1.1 — FINAL SCIENTIFIC CLOSURE REPORT

**Project:** *Evaluation of YOLOv8-Based Sushi Detection and Sensitivity Analysis of Recipe-Based Calorie Estimation* (Target: Jurnal JOUTICA)  
**Repository:** `Redwolfc4/analisi_for_research_2`  
**Phase 1.1 Decision:** **`CONDITIONAL PASS`**  
**Active Locked Model:** `E9_D_synthetic_expansion` (`backend/runs/sushi/E9_D_synthetic_expansion/weights/best.pt`, SHA-256: `fbf41cd7a560b19ac44d125aebac0fc7581bb882e4c33ae92b7cd0acf6d615e8`)

---

## 1. Executive Summary

Phase 1.1 systematically closed all software, metadata, locking, reproducibility, and evaluation-reporting gaps identified after Phase 1 without altering E1–E9 training weights or fabricating missing empirical data:

1. **API Metadata & Strict Model Locking (`PASS`):** Replaced heuristic `"e9_"` path matching in `backend/api/routers/model.py` with SHA-256-verified `backend/api/core/model_registry.json`, and enforced `SUSHI_MODEL_LOCK_MODE=strict` with `SUSHI_ACTIVE_MODEL_ID=E9_D_synthetic_expansion` in `backend/api/core/config.py` and `.env` (disabling silent E8–E2 fallbacks).
2. **Class Alignment & Complete Per-Class Evaluation (`PASS`):** Separated `model_output_classes` (`21`) from `evaluated_classes` (`20`) on `sushi_v7_remediated/test_internal` (`484` images, `2,083` instances), marking `gunkan_nori` as `NOT_EVALUABLE_NO_GROUND_TRUTH` on `test_internal` while documenting its `99.16%` AP50 on `valid` (`34` instances).
3. **`iou_thresh` Propagation Fix, Robustness & Latency (`PASS`):** Fixed `iou_thresh` propagation from `/api/v1/inference/analyze` to `YoloInferenceService.predict(..., iou=iou_thresh)`, verified anti-double counting (`3` -> `2` pieces), ran 18 robustness cases (MAE `1.167` std / `1.278` adp), and benchmarked 30 warm runs on RTX 3080 (`7.73 ms` YOLO / `20.68 ms` HTTP).
4. **Reproducibility & Regression Suites (`PASS`):** Generated SHA-256 dataset manifests (`training_dataset_manifest.csv`, `validation_dataset_manifest.csv`, `test_dataset_manifest.csv`), `scientific_lock_manifest_v2.json`, portable YAML configs, and verified `62/62` backend tests plus frontend `typecheck`, `eslint`, `48/48` vitest, and `next build`.
5. **Remaining Open Gates (Why `CONDITIONAL PASS`):**
   - `Task 1.1.1`: Real independent `gunkan_nori` test set is **`BLOCKED`** (`0` unused real `gunkan_nori` photos locally).
   - `Task 1.1.2`: 19-case human annotation review package is **`PENDING_HUMAN_REVIEW`** (no fabricated sign-off).
   - `Task 1.1.9`: Multi-seed validation is **`NOT_APPLICABLE / RESOURCE_DEFERRED`** (single seed `42` disclosed).

## 2. Deliverable Index

- [`01_phase11_preflight_report.md`](01_phase11_preflight_report.md)
- [`02_gunkan_nori_external_test_report.md`](02_gunkan_nori_external_test_report.md)
- [`03_human_annotation_verification_report.md`](03_human_annotation_verification_report.md)
- [`04_checkpoint_metadata_remediation_report.md`](04_checkpoint_metadata_remediation_report.md)
- [`05_scientific_model_lock_remediation_report.md`](05_scientific_model_lock_remediation_report.md)
- [`06_model_evaluation_class_alignment_report.md`](06_model_evaluation_class_alignment_report.md)
- [`07_comprehensive_per_class_evaluation_report.md`](07_comprehensive_per_class_evaluation_report.md)
- [`08_expanded_robustness_testing_report.md`](08_expanded_robustness_testing_report.md)
- [`09_scientific_reproducibility_report.md`](09_scientific_reproducibility_report.md)
- [`10_multi_seed_validation_report.md`](10_multi_seed_validation_report.md)
- [`11_synthetic_expansion_necessity_report.md`](11_synthetic_expansion_necessity_report.md)
- [`12_independent_reaudit_report.md`](12_independent_reaudit_report.md)
- [`PHASE_01_1_QUALITY_GATE.md`](PHASE_01_1_QUALITY_GATE.md)
- [`PHASE_02_HANDOVER_UPDATED.md`](PHASE_02_HANDOVER_UPDATED.md)

