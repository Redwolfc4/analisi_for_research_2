# Task 01 — Repository Preflight & Baseline Freeze Report

**Date:** 2026-11-27  
**Git HEAD:** `fc0b58617ba5e271684d42c603ea26e97b5289bb`  
**Active Locked Baseline:** `backend/runs/sushi/E9_D_synthetic_expansion/weights/best.pt` (`fbf41cd7a560b19ac44d125aebac0fc7581bb882e4c33ae92b7cd0acf6d615e8`)  
**Current Training Dataset:** `backend/data/sushi_v7_syn/` (`21` Unified21 classes)

## 1. Environment & Hardware

- **OS:** Linux (CachyOS)
- **GPU:** NVIDIA GeForce RTX 3080 Laptop GPU (8,192 MiB total VRAM, 7,649 MiB free)
- **RAM:** 15,327 MiB total (~2,271 MiB available; 31,326 MiB swap)
- **Disk:** 39 GiB free on `/run/media/salahudin/New Volume`
- **Available Acquisition & Generation Tools:** `browser` subagent, `search_web`, `image-generator` subagent, Python `urllib`/`requests`.

## 2. Historical `gunkan_nori` (Class `13`) Distribution in `sushi_v7_syn`

| Split | Images with Class 13 | Instances | Note |
|---|---:|---:|---|
| `train` | 306 | 334 | Includes Private11 + augmentations + 1 synthetic image |
| `valid` | 34 | 34 | Real Private11 valid images |
| `test_internal` | 0 | 0 | 14 mislabeled boxes corrected to `tobiko_gunkan` |

## 3. Deliverables Frozen

- [`baseline_manifest.json`](baseline_manifest.json)
- [`resource_availability.json`](resource_availability.json)

