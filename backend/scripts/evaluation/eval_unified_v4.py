#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Rigorous Evaluation Harness for Sushi AI YOLO Model V4 (21-Class Unified)
=========================================================================
Evaluates:
1. Standard Test Split (sushi_v4_curated/test_internal - 484 images)
2. Hard-Negative Evaluation (edamame, wasabi, ginger, empty tableware - 0 FP target)
3. Specific User Edge Cases:
   - Ichiban Sushi Kani Nigiri on black plate (checks for kani_nigiri detection)
   - 6-plate test image (checks for gunkan_nori detection on top-right plate)
4. Per-class AP50 and overall mAP50, mAP50-95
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
logger = logging.getLogger("SushiEvalV4")

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data" / "sushi_v4_curated"
RUNS_DIR = BASE_DIR / "runs" / "sushi"
MODEL_V4 = RUNS_DIR / "E5_unified_21class_v4" / "weights" / "best.pt"
OUTPUT_DIR = RUNS_DIR / "evaluation_report_v4"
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
    results = {
        "precision": float(metrics.box.mp),
        "recall": float(metrics.box.mr),
        "map50": float(metrics.box.map50),
        "map50_95": float(metrics.box.map),
        "class_names": model.names,
        "class_ap50": {model.names[i]: float(ap) for i, ap in enumerate(metrics.box.ap50)},
    }
    return results

def evaluate_hard_negatives(model_path: Path, conf_thresh: float = 0.25) -> Dict[str, Any]:
    logger.info(f"Evaluating hard-negatives for {model_path.name}...")
    model = YOLO(str(model_path))
    images = list(DATA_DIR.glob("**/hard_neg_*.jpg"))
    total_images = len(images)
    false_positives = 0
    fp_details = []

    for img_path in images:
        res = model.predict(str(img_path), conf=conf_thresh, imgsz=640, device="0", verbose=False)
        boxes = res[0].boxes
        if len(boxes) > 0:
            false_positives += len(boxes)
            detected_classes = [model.names[int(c)] for c in boxes.cls]
            fp_details.append({
                "image": img_path.name,
                "box_count": len(boxes),
                "classes": detected_classes,
                "confidences": [float(conf) for conf in boxes.conf],
            })

    fp_rate = (len(fp_details) / total_images) if total_images > 0 else 0.0
    return {
        "total_hard_negatives": total_images,
        "false_positive_images": len(fp_details),
        "false_positive_boxes": false_positives,
        "fp_image_rate": fp_rate,
        "details": fp_details,
    }

def evaluate_specific_cases(model_path: Path) -> Dict[str, Any]:
    logger.info("Evaluating specific user cases...")
    model = YOLO(str(model_path))
    results = {}

    # Case 1: Ichiban Sushi Kani Nigiri
    ichiban_paths = [
        BRAIN_DIR / "clean_ichiban_kani.jpg",
        BRAIN_DIR / ".user_uploaded" / "media_1795420348408_31cdb11c.jpg",
    ]
    for p in ichiban_paths:
        if p.exists():
            preds = model.predict(str(p), conf=0.15, imgsz=640, device="0", verbose=False)[0]
            boxes = preds.boxes
            detected = []
            for i in range(len(boxes)):
                cls_id = int(boxes.cls[i])
                name = model.names[cls_id]
                conf = float(boxes.conf[i])
                xyxy = boxes.xyxy[i].tolist()
                detected.append({"class_id": cls_id, "name": name, "confidence": conf, "bbox": xyxy})
            
            # Save visual overlay
            res_plotted = preds.plot()
            out_fn = OUTPUT_DIR / f"eval_{p.stem}.jpg"
            cv2.imwrite(str(out_fn), res_plotted)
            
            results[p.name] = {
                "detected_count": len(detected),
                "detections": detected,
                "has_kani_nigiri": any(d["name"] == "kani_nigiri" for d in detected),
                "overlay": str(out_fn),
            }

    # Case 2: 6 Plates Test Image (specifically check top right gunkan_nori)
    test6_path = BRAIN_DIR / ".user_uploaded" / "media_1795420772878_8c8fcce2.jpg"
    if test6_path.exists():
        preds = model.predict(str(test6_path), conf=0.15, imgsz=640, device="0", verbose=False)[0]
        boxes = preds.boxes
        detected = []
        for i in range(len(boxes)):
            cls_id = int(boxes.cls[i])
            name = model.names[cls_id]
            conf = float(boxes.conf[i])
            xyxy = boxes.xyxy[i].tolist()
            detected.append({"class_id": cls_id, "name": name, "confidence": conf, "bbox": xyxy})

        res_plotted = preds.plot()
        out_fn = OUTPUT_DIR / "eval_test_6plates.jpg"
        cv2.imwrite(str(out_fn), res_plotted)

        # Check if top right plate (x > 500, y < 450) has gunkan_nori
        top_right_detected = False
        for d in detected:
            bx = d["bbox"]
            center_x = (bx[0] + bx[2]) / 2.0
            center_y = (bx[1] + bx[3]) / 2.0
            if center_x > 500 and center_y < 450 and d["name"] == "gunkan_nori":
                top_right_detected = True

        results["test_6plates"] = {
            "total_detections": len(detected),
            "detections": detected,
            "gunkan_nori_top_right_detected": top_right_detected,
            "overlay": str(out_fn),
        }

    return results

def main():
    if not MODEL_V4.exists():
        logger.error(f"Model V4 checkpoint not found at: {MODEL_V4}")
        sys.exit(1)

    data_yaml = DATA_DIR / "data.yaml"
    logger.info("=== STARTING MODEL V4 RIGOROUS EVALUATION ===")
    
    val_metrics = evaluate_dataset(MODEL_V4, data_yaml, split="test")
    hard_neg_metrics = evaluate_hard_negatives(MODEL_V4, conf_thresh=0.25)
    cases_metrics = evaluate_specific_cases(MODEL_V4)

    final_report = {
        "model_version": "V4_unified_21class",
        "checkpoint": str(MODEL_V4),
        "dataset": str(DATA_DIR),
        "test_metrics": val_metrics,
        "hard_negatives": hard_neg_metrics,
        "specific_cases": cases_metrics,
    }

    report_path = OUTPUT_DIR / "v4_evaluation_summary.json"
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(final_report, f, indent=2)

    logger.info("=== EVALUATION COMPLETED SUCCESSFULLY ===")
    logger.info(f"Summary JSON saved at: {report_path}")
    print(json.dumps(final_report, indent=2))

if __name__ == "__main__":
    main()

