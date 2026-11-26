# PHASE 2 — HANDOVER DOCUMENT

**From:** Phase 1 (Model & Dataset Scientific Lock)  
**To:** Phase 2 (Nutritional Engine Audit & Physical Weight Benchmarking)  

---

## 1. Locked Phase 1 Assets Ready for Phase 2
- **Locked Model:** `backend/runs/sushi/E9_D_synthetic_expansion/weights/best.pt` (21 classes, `test_internal mAP@50 = 97.00%`)
- **Alternative Clean Model (Preserved):** `backend/runs/sushi/E9_C_augmentation/weights/best.pt` (`test_internal mAP@50 = 97.47%`)
- **Rollback Model (Preserved):** `backend/runs/sushi/E8_unified_21class_v7/weights/best.pt`
- **Locked Dataset:** `backend/data/sushi_v7_remediated/data.yaml` (leakage-remediated, 0 cross-split duplicates)

## 2. Open Items Deferred to Phase 2 & 3
1. **Physical Weight Validation:** Populate `sushiportion_bench_real` with actual laboratory scale measurements to validate B0/B1/B2 calorie error (MAE/MAPE).
2. **External Session Holdout:** Capture an independent restaurant/conveyor video session separate from `WIN_20260701` to establish true session-independent generalization.
3. **Frontend & Manuscript Alignment (Phase 3):** Update `frontend/src/content/evaluation.ts` and JOUTICA manuscript tables with the locked Phase 1 E9 results if E9 is selected as the final publication model.

