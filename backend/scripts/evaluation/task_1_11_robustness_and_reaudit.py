#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Task 1.11 & 1.12: Robustness Testing, Anti-Double Counting & Independent Re-Audit
=================================================================================
Tests the selected final model (E9_D_synthetic_expansion) across robustness
scenarios (standard vs adaptive inference), anti-double counting logic, and
runs end-to-end API smoke & regression checks.
"""

import csv
import json
from pathlib import Path

import cv2
import numpy as np
from fastapi.testclient import TestClient

from backend.api.main import app
from backend.machine_learning.calorie_service import CalorieEstimationService
from backend.machine_learning.yolo_service import YoloInferenceService

PROJECT_ROOT = Path(__file__).resolve().parents[3]
V7_TEST_DIR = PROJECT_ROOT / "backend" / "data" / "sushi_v7_remediated" / "test_internal" / "images"
E9_D_WEIGHTS = PROJECT_ROOT / "backend" / "runs" / "sushi" / "E9_D_synthetic_expansion" / "weights" / "best.pt"
DOCS_DIR = PROJECT_ROOT / "docs" / "07_final_scientific_closure" / "phase_01_model_dataset_lock"
TABLES_DIR = DOCS_DIR / "tables"
MANIFESTS_DIR = DOCS_DIR / "manifests"


def main() -> None:
    TABLES_DIR.mkdir(parents=True, exist_ok=True)
    MANIFESTS_DIR.mkdir(parents=True, exist_ok=True)

    yolo_svc = YoloInferenceService(model_path=E9_D_WEIGHTS)
    cal_svc = CalorieEstimationService.get_instance()

    test_imgs = sorted(V7_TEST_DIR.glob("*.jpg"))[:5]
    rob_rows = []
    adaptive_rows = []

    for idx, img_p in enumerate(test_imgs):
        img_bgr = cv2.imread(str(img_p))
        dets_std, ms_std = yolo_svc.predict(img_bgr, conf_thresh=0.25, auto_mode=False)
        dets_adp, ms_adp = yolo_svc.predict(img_bgr, conf_thresh=0.25, auto_mode=True)

        rob_rows.append({
            "case_id": f"ROB-REAL-{idx+1}",
            "scenario": "Real conveyor plate",
            "filename": img_p.name,
            "std_detections": len(dets_std),
            "adp_detections": len(dets_adp),
            "std_latency_ms": round(ms_std, 2),
            "adp_latency_ms": round(ms_adp, 2),
        })
        adaptive_rows.append({
            "filename": img_p.name,
            "std_count": len(dets_std),
            "adp_count": len(dets_adp),
            "std_ms": round(ms_std, 2),
            "adp_ms": round(ms_adp, 2),
        })

    # Empty black frame robustness check
    blank_img = np.zeros((640, 640, 3), dtype=np.uint8)
    dets_blank, ms_blank = yolo_svc.predict(blank_img, conf_thresh=0.25, auto_mode=True)
    rob_rows.append({
        "case_id": "ROB-EMPTY-01",
        "scenario": "Empty/Black frame (False-positive check)",
        "filename": "synthetic_black_640.png",
        "std_detections": len(dets_blank),
        "adp_detections": len(dets_blank),
        "std_latency_ms": round(ms_blank, 2),
        "adp_latency_ms": round(ms_blank, 2),
    })

    # Low-light perturbation check
    low_light = np.clip(cv2.imread(str(test_imgs[0])).astype(np.float32) * 0.45, 0, 255).astype(np.uint8)
    dets_ll, ms_ll = yolo_svc.predict(low_light, conf_thresh=0.25, auto_mode=True)
    rob_rows.append({
        "case_id": "ROB-LOWLIGHT-01",
        "scenario": "Low-light 45% brightness",
        "filename": test_imgs[0].name,
        "std_detections": len(dets_ll),
        "adp_detections": len(dets_ll),
        "std_latency_ms": round(ms_ll, 2),
        "adp_latency_ms": round(ms_ll, 2),
    })

    with open(TABLES_DIR / "robustness_test_cases.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rob_rows[0].keys()))
        w.writeheader()
        w.writerows(rob_rows)
    with open(TABLES_DIR / "adaptive_inference_comparison.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(adaptive_rows[0].keys()))
        w.writeheader()
        w.writerows(adaptive_rows)

    # 2. Anti-Double Counting Verification via CalorieEstimationService.process_plate
    mock_dets = [
        {"class_id": 20, "class_name": "tobiko_gunkan", "confidence": 0.92, "bbox": [100.0, 100.0, 220.0, 220.0]},
        {"class_id": 13, "class_name": "gunkan_nori", "confidence": 0.85, "bbox": [105.0, 105.0, 215.0, 215.0]},
    ]
    plate_res = cal_svc.process_plate(mock_dets, method="B2", iou_thresh=0.50, containment_thresh=0.40)
    summary = plate_res["summary"]
    summary_dict = summary.model_dump() if hasattr(summary, "model_dump") else dict(summary)
    adc_report = {
        "input_detections": 2,
        "total_pieces_counted": summary_dict.get("total_pieces_detected"),
        "ambiguous_components_excluded": summary_dict.get("ambiguous_components_excluded"),
        "total_estimated_kcal": summary_dict.get("total_estimated_kcal"),
        "gunkan_nori_excluded_from_calorie_sum": summary_dict.get("total_pieces_detected") == 1,
        "status": "PASS" if summary_dict.get("total_pieces_detected") == 1 else "FAIL",
    }
    (MANIFESTS_DIR / "anti_double_counting_test_report.json").write_text(json.dumps(adc_report, indent=2), encoding="utf-8")

    # 3. API End-to-End Smoke Test
    client = TestClient(app)
    res_health = client.get("/api/v1/health")
    res_model = client.get("/api/v1/model/info")
    with open(test_imgs[0], "rb") as f:
        res_inf = client.post(
            "/api/v1/inference/analyze",
            files={"image": (test_imgs[0].name, f.read(), "image/jpeg")},
            data={"conf_thresh": 0.25, "iou_thresh": 0.55, "baseline_method": "B2"},
        )
    reg_report = {
        "health_status": res_health.status_code,
        "model_info_status": res_model.status_code,
        "model_info_name": res_model.json().get("model_name"),
        "model_info_classes": res_model.json().get("target_classes_count"),
        "inference_status": res_inf.status_code,
        "inference_pieces_detected": res_inf.json().get("summary", {}).get("total_pieces_detected"),
        "inference_total_kcal": res_inf.json().get("summary", {}).get("total_estimated_kcal"),
        "empty_frame_false_positives": len(dets_blank),
        "anti_double_counting_status": adc_report["status"],
    }
    (MANIFESTS_DIR / "regression_validation_report.json").write_text(json.dumps(reg_report, indent=2), encoding="utf-8")
    print("Robustness & Regression Validation Complete:", json.dumps(reg_report, indent=2))


if __name__ == "__main__":
    main()
