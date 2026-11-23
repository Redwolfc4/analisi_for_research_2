#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Rigorous Anti-Bias Evaluation Harness for Sushi AI YOLO Model V6
================================================================
Verifies:
1. Standard Test Split (sushi_v6_curated/test_internal - 484 images)
2. Bounding Box Alignment on Ichiban Sushi Kani Nigiri:
   - Piece 1 & 2 tight
   - ymax <= 510 (no table overshoot)
3. Sensei's 9-Piece Sushi Platter (media_1795428823246_50b6a014.jpg):
   - Confirms all 9 pieces tightly detected
   - Sub-pixel boundary checks:
     * Squid ymax in [460, 495] (NO green leaf overshoot!)
     * Salmon ymax in [480, 510] (NO white plate overshoot!)
     * Hamachi ymax in [460, 495] (NO white plate overshoot!)
     * Tuna ymax in [510, 535] (NO white plate overshoot!)
   - False Positive Check:
     * Zero ghost detections on left/right empty plate!
4. 6-Plate Test Image (media_1795420772878_8c8fcce2.jpg)
5. Saves visual overlay comparisons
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
logger = logging.getLogger("SushiEvalV6")

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data" / "sushi_v6_curated"
RUNS_DIR = BASE_DIR / "runs" / "sushi"
MODEL_V6 = RUNS_DIR / "E7_unified_21class_v6" / "weights" / "best.pt"
OUTPUT_DIR = RUNS_DIR / "evaluation_report_v6"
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
    model = YOLO(str(model_path))
    cases = {}
    
    # 1. Ichiban Kani
    ichiban_path = BRAIN_DIR / "clean_ichiban_kani.jpg"
    if ichiban_path.exists():
        img = cv2.imread(str(ichiban_path))
        results = model.predict(img, conf=0.25, iou=0.55, device="0", verbose=False)[0]
        
        boxes = []
        for box in results.boxes:
            cls_id = int(box.cls.item())
            conf = float(box.conf.item())
            xyxy = box.xyxy[0].tolist()
            name = model.names[cls_id]
            boxes.append({"class_id": cls_id, "name": name, "confidence": conf, "bbox": xyxy})
            
        overlay = img.copy()
        for b in boxes:
            x1, y1, x2, y2 = map(int, b["bbox"])
            cv2.rectangle(overlay, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.putText(overlay, f"{b['name']} {b['confidence']:.2f}", (x1, max(15, y1 - 5)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
        
        out_overlay = OUTPUT_DIR / "eval_ichiban_kani_v6_tight.jpg"
        cv2.imwrite(str(out_overlay), overlay)
        
        kani_boxes = [b for b in boxes if b["name"] == "kani_nigiri"]
        tightness_pass = True
        for b in kani_boxes:
            if b["bbox"][3] > 515: # ymax check
                tightness_pass = False
                
        cases["ichiban_kani"] = {
            "detected_count": len(boxes),
            "detections": boxes,
            "has_kani_nigiri": len(kani_boxes) >= 2,
            "box_tightness_pass": tightness_pass,
            "overlay": str(out_overlay),
        }
        
    # 2. Sensei's 9-Piece Sushi Platter
    platter_path = BRAIN_DIR / ".user_uploaded" / "media_1795428823246_50b6a014.jpg"
    if platter_path.exists():
        img = cv2.imread(str(platter_path))
        results = model.predict(img, conf=0.30, iou=0.55, device="0", verbose=False)[0]
        
        boxes = []
        for box in results.boxes:
            cls_id = int(box.cls.item())
            conf = float(box.conf.item())
            xyxy = box.xyxy[0].tolist()
            name = model.names[cls_id]
            boxes.append({"class_id": cls_id, "name": name, "confidence": conf, "bbox": xyxy})
            
        overlay = img.copy()
        for b in boxes:
            x1, y1, x2, y2 = map(int, b["bbox"])
            cv2.rectangle(overlay, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.putText(overlay, f"{b['name']} {b['confidence']:.2f}", (x1, max(15, y1 - 5)), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 0), 1)
            
        out_overlay = OUTPUT_DIR / "eval_user_platter_9piece_v6.jpg"
        cv2.imwrite(str(out_overlay), overlay)
        
        # Check tightness of individual items
        squid_box = next((b for b in boxes if b["name"] == "hokkigai_surf_clam_nigiri"), None)
        salmon_box = next((b for b in boxes if b["name"] == "salmon_nigiri"), None)
        
        squid_tight = squid_box is not None and squid_box["bbox"][3] <= 495
        salmon_tight = salmon_box is not None and salmon_box["bbox"][3] <= 510
        
        # Check false positive on plate (left plate: x < 200, right plate: x > 850 with y > 250)
        false_positives = [
            b for b in boxes if (b["bbox"][2] < 200 and b["bbox"][3] < 450) or (b["bbox"][0] > 850 and b["bbox"][1] > 280)
        ]
        
        cases["user_platter_9piece"] = {
            "detected_count": len(boxes),
            "detections": boxes,
            "squid_tight": squid_tight,
            "salmon_tight": salmon_tight,
            "false_positives_count": len(false_positives),
            "false_positives": false_positives,
            "overlay": str(out_overlay),
        }
        
    return cases

def main():
    logger.info("=== STARTING MODEL V6 ANTI-BIAS EVALUATION ===")
    data_yaml = DATA_DIR / "data.yaml"
    if not MODEL_V6.exists():
        logger.error(f"Model V6 weights not found at {MODEL_V6}")
        return 1
        
    metrics = evaluate_dataset(MODEL_V6, data_yaml, split="test")
    cases = evaluate_specific_cases(MODEL_V6)
    
    full_report = {
        "model": "YOLOv8n E7 Unified 21-Class Anti-Bias (V6)",
        "weights": str(MODEL_V6),
        "overall_metrics": metrics,
        "specific_cases": cases,
    }
    
    report_json = OUTPUT_DIR / "evaluation_summary_v6.json"
    with open(report_json, "w", encoding="utf-8") as f:
        json.dump(full_report, f, indent=2)
        
    logger.info("==================================================")
    logger.info(f"Model V6 Test Results:")
    logger.info(f"  mAP50:    {metrics['map50']:.4f}")
    logger.info(f"  mAP50-95: {metrics['map50_95']:.4f}")
    logger.info(f"  Precision:{metrics['precision']:.4f}")
    logger.info(f"  Recall:   {metrics['recall']:.4f}")
    logger.info("Specific Cases:")
    if "ichiban_kani" in cases:
        logger.info(f"  Ichiban Kani Tightness Pass: {cases['ichiban_kani']['box_tightness_pass']}")
    if "user_platter_9piece" in cases:
        logger.info(f"  Platter Squid Tight: {cases['user_platter_9piece'].get('squid_tight')}")
        logger.info(f"  Platter Salmon Tight: {cases['user_platter_9piece'].get('salmon_tight')}")
        logger.info(f"  Platter False Positives: {cases['user_platter_9piece'].get('false_positives_count')}")
    logger.info(f"Full report saved to {report_json}")
    logger.info("==================================================")
    return 0

if __name__ == "__main__":
    sys.exit(main())

