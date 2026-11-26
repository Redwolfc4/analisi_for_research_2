# Phase 1.1 Preflight & Baseline Freeze Report

**Date:** 2026-11-26  
**Repository:** `Redwolfc4/analisi_for_research_2`  
**Local Workspace:** `/run/media/salahudin/New Volume/github/analisi_for_research_2`  
**Baseline Git Commit:** `6add274f7eefffc2482a1827128701b21c1ed2b4`

---

## 1. Environment Snapshot

Verified from [`manifests/environment_snapshot.json`](manifests/environment_snapshot.json):

- **OS:** `Linux-7.2.9-1-cachyos-x86_64-with-glibc2.44`
- **Python:** `3.14.7` (`./backend/Env/bin/python`)
- **PyTorch / CUDA:** `2.15.0+cu132` (`cuda_available: true`, CUDA `13.2`)
- **GPU:** `NVIDIA GeForce RTX 3080 Laptop GPU` (8,192 MiB VRAM)
- **Key Libraries:** `ultralytics==8.4.218`, `opencv==5.1.0`, `pillow==13.0.0`, `numpy==2.5.5`, `pandas==3.1.1`, `fastapi==0.165.0`

## 2. Resource Availability & Constraints

Verified from [`manifests/resource_availability_report.json`](manifests/resource_availability_report.json):

- **CPU:** 16 cores
- **System RAM:** 15,328 MiB total, ~1,379 MiB available at preflight (13,948 MiB used; 31,327 MiB swap)
- **Disk:** 68.36 GiB total, 38.29 GiB free
- **Image Generation Quota:** Antigravity `image-generator` previously encountered HTTP 429 quota limits in Phase 1 after 3 generated images.
- **Operational Constraint:** Any heavy training/evaluation run must keep `workers=2` and `cache=False` to avoid OOM.

## 3. Baseline Checkpoint Freeze (SHA-256)

Verified from [`manifests/phase11_baseline_manifest.json`](manifests/phase11_baseline_manifest.json):

| Model ID | Checkpoint Path | SHA-256 |
|---|---|---|
| `E9_D_synthetic_expansion` | `backend/runs/sushi/E9_D_synthetic_expansion/weights/best.pt` | `fbf41cd7a560b19ac44d125aebac0fc7581bb882e4c33ae92b7cd0acf6d615e8` |
| `E9_C_augmentation` | `backend/runs/sushi/E9_C_augmentation/weights/best.pt` | `fb872f39a0dc1bdd5fedfb02e49541d39345be4b9deef648e5055a2bd2f75bdd` |
| `E9_E_class_balanced` | `backend/runs/sushi/E9_E_class_balanced/weights/best.pt` | `df408c32ea63e9aad401349c15b1b22048e4a67a62a3839042f8df8b1cec0875` |
| `E9_control` | `backend/runs/sushi/E9_control/weights/best.pt` | `2c93f84efbd4fe75f17c80ece64302f7d968d36d31446f82e3ff8786fb0fa611` |
| `E8_unified_21class_v7` | `backend/runs/sushi/E8_unified_21class_v7/weights/best.pt` | `4ac775cfc7e6230dff9b02084b08758d60d70ead4c50efd59b497c6ed31fe0eb` |

## 4. Local Archive Inspection

- `sushi-4.v6i.yolov8.zip` (Public10, CC BY 4.0): contains no `gunkan_nori` class.
- `sushi.v1i.yolov8.zip` (Private11, Private license): already extracted and merged into `sushi_v6_curated` / `sushi_v7_remediated`.
- `backend/data/sushiportion_bench_real/images/`: empty (`0` image files).

