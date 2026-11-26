# 12 — Robustness, Generalization & Application Integration Report

**Task:** Task 1.11  
**Integrated Model:** `backend/runs/sushi/E9_D_synthetic_expansion/weights/best.pt`  
**Rollback Target:** `backend/runs/sushi/E8_unified_21class_v7/weights/best.pt`  

---

## 1. Robustness & Anti-Double Counting Verification
- **Real Conveyor Plates (5 test scenes):** Consistent detection counts under both standard (`auto_mode=False`) and adaptive (`auto_mode=True`) inference.
- **Empty/Black Frame (`ROB-EMPTY-01`):** `0` false-positive detections.
- **Low-Light Perturbation (`ROB-LOWLIGHT-01`, 45% brightness):** Stable detection under degraded illumination.
- **Anti-Double Counting (`CalorieEstimationService.process_plate`):** Verified `gunkan_nori` overlapping `tobiko_gunkan` (`containment >= 0.40`) is excluded (`total_pieces_detected == 1`, `PASS`).

## 2. Application Integration & Rollback
- Updated `backend/.env` (`SUSHI_MODEL_PATH=backend/runs/sushi/E9_D_synthetic_expansion/weights/best.pt`, `SUSHI_MODEL_EPOCHS=20`) and `backend/api/routers/model.py` (`e9_` metrics loader from `evaluation_summary.json`).
- Rollback manifest saved in `manifests/model_rollback_manifest.json`.
- Evidence: `tables/robustness_test_cases.csv`, `tables/adaptive_inference_comparison.csv`, `manifests/anti_double_counting_test_report.json`.

