# 02 — E8 Model Integrity & Scientific Baseline Audit

**Task:** Task 1.1  
**Model Audited:** `backend/runs/sushi/E8_unified_21class_v7/weights/best.pt`  
**Status:** PASS (Integrity Verified)

---

## 1. Checkpoint & Architecture Verification
- **SHA-256:** `4ac775cfc7e6230dff9b02084b08758d60d70ead4c50efd59b497c6ed31fe0eb`
- **Architecture:** YOLOv8n (`3,142,863` parameters, 21 classes)
- **Training Config (`args.yaml`):** Initial weights `E7_unified_21class_v6/weights/best.pt`, `epochs=15`, `batch=16`, `imgsz=640`, `optimizer=AdamW`, `lr0=0.0003`, `seed=42`.
- **Lineage:** `yolov8n.pt` → `E4` (20-class) → `E5` → `E6` → `E7` → `E8`.

## 2. Class Mapping & Nutrition Schema Compatibility
- **Model Head vs `sushi_v6_curated/data.yaml`:** 21/21 classes match (`model_head_matches_v6_yaml: true`).
- **Model Head vs `usda_verified_nutrition_reference_v4.csv`:** 0 missing classes (`missing_in_nutrition_schema_v4: []`).

## 3. Verified Metrics (Validation vs. Internal Test)
| Split | Precision | Recall | mAP@50 | mAP@50-95 | Source |
|---|---:|---:|---:|---:|---|
| **Validation (Peak Epoch 13)** | 93.87% | 92.86% | 96.64% | 79.91% | `results.csv` |
| **Validation (Final Epoch 15)** | 92.16% | 94.89% | 96.48% | 79.79% | `results.csv` |
| **Internal Test (`test_internal` v6)** | 94.54% | 91.49% | 91.94% | 73.96% | `evaluation_summary_v7.json` |

## 4. Evidence Artifacts
- `manifests/e8_checkpoint_manifest.json`
- `manifests/e8_verified_metrics.json`
- `manifests/e8_class_mapping.json`
- `manifests/e8_training_lineage.json`

