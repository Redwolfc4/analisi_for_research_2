# Task 09 — E11 Controlled Fine-Tuning Report

- **Initial Checkpoint:** `E10_gunkan_nori_expansion/weights/best.pt` (`c581bfbc...4202`)
- **Hyperparameters:** `YOLOv8n`, `imgsz=640`, `batch=16`, `AdamW`, `lr0=0.0002`, `seed=42`, `patience=10`, `workers=2`, `cache=False`, `amp=True`, `deterministic=True`.
- **Runs Executed (`manifests/checkpoint_manifest.json`):**
  1. `E11_pilot_3ep` (`3` epochs on `sushi_v9`): verified empty-label loading & zero NaNs.
  2. `E11_control` (`20` epochs on `sushi_v8` without hard negatives): `best.pt` saved.
  3. `E11_B_hard_negative_200` (`20` epochs on `sushi_v9` with `210` synthetic hard negatives): `best.pt` (`SHA-256: 95758a87106d2af633431b7e77e83540dc1d5c1849d4d013432f74ca80894583`).

