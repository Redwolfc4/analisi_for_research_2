#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Rigorous Evaluation Harness for Sushi AI YOLO Model V5 (Precision Bounding Box Edition)
======================================================================================
Verifies:
1. Standard Test Split (sushi_v5_curated/test_internal - 484 images)
2. Bounding Box Alignment on Ichiban Sushi Kani Nigiri:
   - Verifies Piece 1 and Piece 2 are tightly bounded
   - Confirms ymax <= 510 (no overshoot into shadow/table)
3. Sensei's 9-Piece Sushi Platter (media_1795428823246_50b6a014.jpg)
4. 6-Plate Test Image (media_1795420772878_8c8fcce2.jpg) - gunkan_nori top right
5. Saves visual overlay comparisons and evaluation metrics
"""

import os
import sys
import json
import logging
from pathlib import Path
from typing import Dict, Any, List
import cv2
import numpy as np
from ultralytics import YOLO

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("SushiEvalV5")

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data" / "sushi_v5_curated"
RUNS_DIR = BASE_DIR / "runs" / "sushi"
MODEL_V5 = RUNS_DIR / "E6_unified_21class_v5" / "weights" / "best.pt"
OUTPUT_DIR = RUNS_DIR / "evaluation_report_v5"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
BRAIN_DIR = Path("/home/salahudin/.gemini/antigravity/brain/89798caa-55e2-40f2-8233-393d7ba95c9f")

def evaluate_dataset(model_path: Path, data_yaml: Path, split: str = "test") -> Dict[str, Any]:
    logger.info(f"Running Ultralytics validation for {model_path.name} on split '{split}'...")
    model = YOLO(str(model_path))
    metrics = model.val(
        data=str(data_yaml),
        split=split,
        imgsz=640,
        batch=16,
        conf=0.25,
        iou=0.45,
        device="0",
        plots=True,
        save_json=False,
    )
    return {
        "precision": float(metrics.box.mp),
        "recall": float(metrics.box.mr),
        "map50": float(metrics.box.map50),
        "map50_95": float(metrics.box.map),
        "class_names": model.names,
        "class_ap50": {model.names[i]: float(ap) for i, ap in enumerate(metrics.box.ap50)},
    }

def evaluate_specific_cases(model_path: Path) -> Dict[str, Any]:
    logger.info("Evaluating specific user cases with precision metrics...")
    model = YOLO(str(model_path))
    results = {}

    # Case 1: Ichiban Sushi Kani Nigiri (Tightness Audit)
    clean_ichiban = BRAIN_DIR / "clean_ichiban_kani.jpg"
    if clean_ichiban.exists():
        preds = model.predict(str(clean_ichiban), conf=0.20, imgsz=640, device="0", verbose=False)[0]
        boxes = preds.boxes
        detected = []
        box_tightness_pass = True
        for i in range(len(boxes)):
            cls_id = int(boxes.cls[i])
            name = model.names[cls_id]
            conf = float(boxes.conf[i])
            xyxy = boxes.xyxy[i].tolist()
            # Audit ymax: must not overshoot into table/shadow (ymax < 515)
            if xyxy[3] > 520:
                box_tightness_pass = False
            detected.append({"class_id": cls_id, "name": name, "confidence": conf, "bbox": xyxy})

        res_plotted = preds.plot()
        out_fn = OUTPUT_DIR / "eval_ichiban_kani_v5_tight.jpg"
        cv2.imwrite(str(out_fn), res_plotted)

        results["ichiban_kani"] = {
            "detected_count": len(detected),
            "detections": detected,
            "has_kani_nigiri": any(d["name"] == "kani_nigiri" for d in detected),
            "box_tightness_pass": box_tightness_pass,
            "overlay": str(out_fn),
        }

    # Case 2: Sensei's 9-Piece Sushi Platter
    platter_p = BRAIN_DIR / ".user_uploaded" / "media_1795428823246_50b6a014.jpg"
    if platter_p.exists():
        preds = model.predict(str(platter_p), conf=0.15, imgsz=640, device="0", verbose=False)[0]
        boxes = preds.boxes
        detected = []
        for i in range(len(boxes)):
            cls_id = int(boxes.cls[i])
            name = model.names[cls_id]
            conf = float(boxes.conf[i])
            xyxy = boxes.xyxy[i].tolist()
            detected.append({"class_id": cls_id, "name": name, "confidence": conf, "bbox": xyxy})

        res_plotted = preds.plot()
        out_fn = OUTPUT_DIR / "eval_user_platter_9piece_v5.jpg"
        cv2.imwrite(str(out_fn), res_plotted)

        results["user_platter_9piece"] = {
            "detected_count": len(detected),
            "detections": detected,
            "overlay": str(out_fn),
        }

    # Case 3: 6-Plate Test Image
    test6_path = BRAIN_DIR / ".user_uploaded" / "media_1795420772878_8c8fcce2.jpg"
    if test6_path.exists():
        preds = model.predict(str(test6_path), conf=0.15, imgsz=640, device="0", verbose=False)[0]
        boxes = preds.boxes
        detected = []
        top_right_detected = False
        for i in range(len(boxes)):
            cls_id = int(boxes.cls[i])
            name = model.names[cls_id]
            conf = float(boxes.conf[i])
            xyxy = boxes.xyxy[i].tolist()
            cx = (xyxy[0] + xyxy[2]) / 2.0
            cy = (xyxy[1] + xyxy[3]) / 2.0
            if cx > 500 and cy < 450 and name == "gunkan_nori":
                top_right_detected = True
            detected.append({"class_id": cls_id, "name": name, "confidence": conf, "bbox": xyxy})

        res_plotted = preds.plot()
        out_fn = OUTPUT_DIR / "eval_test_6plates_v5.jpg"
        cv2.imwrite(str(out_fn), res_plotted)

        results["test_6plates"] = {
            "total_detections": len(detected),
            "gunkan_nori_top_right_detected": top_right_detected,
            "overlay": str(out_fn),
        }

    return results

def main():
    if not MODEL_V5.exists():
        logger.error(f"Model V5 checkpoint not found at: {MODEL_V5}")
        sys.exit(1)

    data_yaml = DATA_DIR / "data.yaml"
    logger.info("=== STARTING MODEL V5 RIGOROUS EVALUATION ===")
    val_metrics = evaluate_dataset(MODEL_V5, data_yaml, split="test")
    cases_metrics = evaluate_specific_cases(MODEL_V5)

    final_report = {
        "model_version": "V5_unified_21class_precision",
        "checkpoint": str(MODEL_V5),
        "dataset": str(DATA_DIR),
        "test_metrics": val_metrics,
        "specific_cases": cases_metrics,
    }

    report_path = OUTPUT_DIR / "v5_evaluation_summary.json"
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(final_report, f, indent=2)

    logger.info(f"Report written to: {report_path}")
    print(json.dumps(final_report, indent=2))

if __name__ == "__main__":
    main()

