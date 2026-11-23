#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Rigorous Evaluation Harness for Sushi AI YOLO Models (E2 vs E4 Unified v3)
==========================================================================
Evaluates detection models on:
1. Standard Test Split (sushi_v3_curated/test - 484 images)
2. Hard-Negative Evaluation (edamame, wasabi, ginger, plates, bowls - False Positive Rate)
3. External Moriawase Benchmarks (google_sushi_moriawase.jpg, user_sushi_moriawase_plate.jpg)
4. Class Distribution & Confusion Diagnostics

Saves comprehensive metrics to JSON and visual overlay comparisons.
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
logger = logging.getLogger("SushiEval")

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data" / "sushi_v3_curated"
RUNS_DIR = BASE_DIR / "runs" / "sushi"

E2_CHECKPOINT = BASE_DIR / "runs" / "sushi" / "E2_stage2_private11" / "weights" / "best.pt"
E4_CHECKPOINT = BASE_DIR / "runs" / "sushi" / "E4_unified_20class_v3" / "weights" / "best.pt"

BENCHMARK_DIR = DATA_DIR / "benchmark_external"
OUTPUT_DIR = RUNS_DIR / "evaluation_report_v3"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def evaluate_dataset(model_path: Path, data_yaml: Path, split: str = "test") -> Dict[str, Any]:
    """Run standard YOLO validation using Ultralytics validator."""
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
    
    # Extract overall metrics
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
    """
    Evaluates false positive rate on verified non-sushi images
    (edamame, wasabi, ginger, salad greens, empty tableware).
    Target: 0 false positive boxes.
    """
    logger.info(f"Evaluating hard-negatives for {model_path.name}...")
    model = YOLO(str(model_path))
    
    # Collect all hard-negatives in dataset
    images = list(DATA_DIR.glob("**/hard_neg_*.jpg"))
    total_images = len(images)
    total_fp_boxes = 0
    fp_details = []
    
    for img_path in images:
        pred = model.predict(source=str(img_path), conf=conf_thresh, iou=0.45, verbose=False)[0]
        boxes = pred.boxes
        num_boxes = len(boxes)
        if num_boxes > 0:
            total_fp_boxes += num_boxes
            detected_classes = [model.names[int(cls_id)] for cls_id in boxes.cls.cpu().numpy()]
            confidences = [float(c) for c in boxes.conf.cpu().numpy()]
            fp_details.append({
                "image": img_path.name,
                "fp_count": num_boxes,
                "classes": detected_classes,
                "confidences": confidences,
            })
            
    fp_rate = (len(fp_details) / total_images) if total_images > 0 else 0.0
    return {
        "total_negative_images": total_images,
        "clean_images_count": total_images - len(fp_details),
        "images_with_fp": len(fp_details),
        "total_fp_boxes": total_fp_boxes,
        "fp_rate": fp_rate,
        "details": fp_details,
    }


def evaluate_moriawase_benchmark(model_path: Path, img_path: Path, conf_thresh: float = 0.20) -> Dict[str, Any]:
    """Evaluates multi-piece sushi plate inferencing."""
    if not img_path.exists():
        logger.warning(f"Benchmark image not found: {img_path}")
        return {}
        
    model = YOLO(str(model_path))
    pred = model.predict(source=str(img_path), conf=conf_thresh, iou=0.45, verbose=False)[0]
    boxes = pred.boxes
    
    detected = []
    for box in boxes:
        cls_id = int(box.cls.item())
        conf = float(box.conf.item())
        xyxy = [float(v) for v in box.xyxy[0].cpu().numpy()]
        detected.append({
            "class_id": cls_id,
            "class_name": model.names[cls_id],
            "confidence": conf,
            "bbox": xyxy,
        })
        
    # Save visual rendering
    annotated = pred.plot()
    out_img_name = f"{model_path.parent.parent.name}_{img_path.stem}_pred.jpg"
    out_path = OUTPUT_DIR / out_img_name
    cv2.imwrite(str(out_path), annotated)
    
    return {
        "image": img_path.name,
        "detections_count": len(detected),
        "detections": detected,
        "visualization_path": str(out_path),
    }


def main():
    data_yaml = DATA_DIR / "data.yaml"
    google_img = BENCHMARK_DIR / "images" / "google_sushi_moriawase.jpg"
    user_img = BENCHMARK_DIR / "images" / "user_sushi_moriawase_plate.jpg"
    
    report = {
        "baseline_e2": {},
        "unified_e4": {},
        "comparison": {}
    }
    
    # 1. Evaluate E2 Baseline if exists
    if E2_CHECKPOINT.exists():
        logger.info("=== EVALUATING BASELINE E2 (11 classes) ===")
        report["baseline_e2"]["hard_negatives"] = evaluate_hard_negatives(E2_CHECKPOINT)
        report["baseline_e2"]["google_moriawase"] = evaluate_moriawase_benchmark(E2_CHECKPOINT, google_img)
        report["baseline_e2"]["user_moriawase"] = evaluate_moriawase_benchmark(E2_CHECKPOINT, user_img)
    else:
        logger.warning(f"Baseline checkpoint not found at {E2_CHECKPOINT}")
        
    # 2. Evaluate Unified E4
    if E4_CHECKPOINT.exists():
        logger.info("=== EVALUATING UNIFIED E4 (20 classes) ===")
        report["unified_e4"]["test_metrics"] = evaluate_dataset(E4_CHECKPOINT, data_yaml, split="test")
        report["unified_e4"]["hard_negatives"] = evaluate_hard_negatives(E4_CHECKPOINT)
        report["unified_e4"]["google_moriawase"] = evaluate_moriawase_benchmark(E4_CHECKPOINT, google_img)
        report["unified_e4"]["user_moriawase"] = evaluate_moriawase_benchmark(E4_CHECKPOINT, user_img)
    else:
        logger.error(f"E4 checkpoint not found at {E4_CHECKPOINT}! Retraining might still be in progress.")
        sys.exit(1)
        
    # Save final report
    report_json_path = OUTPUT_DIR / "evaluation_summary.json"
    with open(report_json_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
        
    logger.info(f"Evaluation finished successfully. Report saved to {report_json_path}")


if __name__ == "__main__":
    main()
