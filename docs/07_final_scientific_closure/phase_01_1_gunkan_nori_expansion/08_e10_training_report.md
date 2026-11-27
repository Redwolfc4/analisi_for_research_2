# Task 08 — E10 Training Report

**Experiment:** `E10_gunkan_nori_expansion`  
**Initial Checkpoint:** `backend/runs/sushi/E9_D_synthetic_expansion/weights/best.pt` (`fbf41cd...d615e8`)  
**Dataset:** `backend/data/sushi_v8_gunkan_nori_expanded/data.yaml` (`3,021` train / `549` valid / `484` test_internal)

## 1. Pilot & Full Training Configuration

- **Pilot (`E10_pilot_3ep`):** `3` epochs, `imgsz=640`, `batch=16`, `AdamW`, `lr0=0.0003`, `seed=42`, `workers=2`, `cache=False`, `amp=True`, `deterministic=True` -> completed with zero NaNs (`manifests/pilot_training_results.json`).
- **Full Training (`E10_gunkan_nori_expansion`):** `30` epochs (`patience=12`), same deterministic hyperparameters.

## 2. Resulting Artifacts (`manifests/checkpoint_manifest.json`)

- **`best.pt`:** `backend/runs/sushi/E10_gunkan_nori_expansion/weights/best.pt` (`SHA-256: c581bfbc05a7b9adaa022988229c9fa64b08db45dce08c904e59e9c7b4614202`)
- **`last.pt`:** `backend/runs/sushi/E10_gunkan_nori_expansion/weights/last.pt` (`SHA-256: ce3446392a07422aa88e50b06a7e7acc46b5c256f6c0e7fd3543d190d8ff7b16`)
- **Final Validation Metrics (`valid`, 549 images):** Precision `86.93%`, Recall `95.90%`, mAP50 `93.585%`, mAP50-95 `76.971%`.

