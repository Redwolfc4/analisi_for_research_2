# Task 1.1.7 — Expanded Robustness, `iou_thresh` Fix & Performance Benchmark Report

**Status:** `PASS`  
**Evidence:** [`tables/robustness_test_cases.csv`](tables/robustness_test_cases.csv), [`tables/adaptive_inference_comparison.csv`](tables/adaptive_inference_comparison.csv), [`manifests/anti_double_counting_verification.json`](manifests/anti_double_counting_verification.json), [`manifests/performance_benchmark_results.json`](manifests/performance_benchmark_results.json)

---

## 1. Expanded Robustness Test Suite (`18` Cases)

Evaluated via [`phase11_expanded_robustness_and_bench.py`](../../../backend/scripts/evaluation/phase11_expanded_robustness_and_bench.py):
- **12 real `test_internal` crowded/mixed plates** (`ROB-TEST-01`..`ROB-TEST-12`): ground-truth counts `5`–`8`, absolute error `0`–`3`.
- **1 real `valid` `gunkan_nori` plate** (`ROB-16`): ground-truth `9`, predicted `8` (abs error `1`).
- **1 real hard negative plate** (`ROB-14`, `neg_platter_left_plate_0.jpg`): standard mode `0` detections (`0` error); adaptive mode `2` false-positive detections (`43.12 ms`).
- **3 controlled perturbations** (`ROB-05` low-res, `ROB-06` low-light 45%, `ROB-07` bright-light 135%): predicted `8`–`9` vs. `7` GT.
- **1 synthetic blank check** (`ROB-15`): `0` detections in both standard and adaptive modes.
- **Counting MAE:** `1.167` (standard) vs. `1.278` (adaptive).

## 2. Anti-Double Counting Verification

Verified via `CalorieEstimationService.process_plate(method="B2", iou_thresh=0.50, containment_thresh=0.40)`:
- Input detections: `3` (`tobiko_gunkan` + overlapping `gunkan_nori` + separate `maguro_tuna_nigiri`)
- Total pieces counted: `2`
- Ambiguous components excluded: `1`
- Separate dishes preserved: `true` (`status: PASS`)

## 3. API `iou_thresh` Propagation Fix

- Updated [`backend/machine_learning/yolo_service.py`](../../../backend/machine_learning/yolo_service.py) (`YoloInferenceService.predict` now accepts `iou_thresh: float = 0.55` and passes `iou=iou_thresh` to `self.model.predict()`).
- Updated [`backend/api/routers/inference.py`](../../../backend/api/routers/inference.py) to forward `iou_thresh=iou_thresh` to `yolo_svc.predict()`.
- Verified via `TestClient` (`iou_thresh_propagated_to_yolo: true`) and full backend test suite (`62/62` tests passing).

## 4. 30-Iteration Warm Sequential Performance Benchmark

Measured on `cuda:0` (`NVIDIA GeForce RTX 3080 Laptop GPU`, 3 warmup + 30 measured runs):
- **YOLO Inference Latency:** mean `7.73 ms`, median `7.33 ms`, std `1.27 ms`, p95 `11.12 ms`
- **Full HTTP Roundtrip (`/api/v1/inference/analyze`):** mean `20.68 ms`, median `19.20 ms`, std `4.88 ms`, p95 `26.83 ms`

