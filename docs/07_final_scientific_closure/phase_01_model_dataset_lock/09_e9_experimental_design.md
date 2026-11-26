# 09 — Controlled E9 Experimental Design & Training Setup

**Task:** Task 1.8  
**Status:** PASS  

---

## 1. Clean Lineage Policy
- Because `E8_unified_21class_v7` inherited weights from `E7`–`E4` trained on `sushi_v6_curated` (before temporal/duplicate leakage remediation), all **E9** experiments are trained from clean COCO pretrained **`backend/weights/yolov8n.pt`** to guarantee zero test-set lineage contamination.

## 2. Experimental Matrix
| Experiment | Dataset Variant | Initial Weights | Protocol |
|---|---|---|---|
| **E8 (Historical)** | `sushi_v6_curated` | `E7` | 15 epochs, AdamW `lr0=0.0003`, `seed=42` |
| **E9-Control** | `sushi_v7_remediated` | `yolov8n.pt` | 20 epochs, `batch=16`, `imgsz=640`, AdamW `lr0=0.001`, `seed=42` |
| **E9-C (Augmentation)** | `sushi_v7_aug` | `yolov8n.pt` | Same protocol + controlled minority `train` augmentation |
| **E9-D (Synthetic Pilot)** | `sushi_v7_syn` | `yolov8n.pt` | Same protocol + 3 `ACCEPTED_SYNTHETIC` pilot images & augs in `train` |
| **E9-E (Class Balanced)** | `sushi_v7_bal` | `yolov8n.pt` | Same protocol + minority oversampling balancing in `train` |

## 3. Pilot Training Verification (Task 1.8D)
- 2-epoch pilot (`E9_pilot_check`) completed in `0.019 hours`, peak VRAM `2.55 GB`, `mAP@50 = 0.8113`, zero NaNs, clean gradient convergence.

