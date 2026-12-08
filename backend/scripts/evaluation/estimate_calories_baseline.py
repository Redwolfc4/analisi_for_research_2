#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sushi AI: Baseline Calorie Estimation CLI (Tahap 5E)
===================================================
Executes end-to-end inference from sushi images to structured calorie estimates
using YOLOv8n E2 Stage 2 and verified USDA FoodData Central references.

Supports Baselines:
- B0: Direct complete dish lookup
- B1: Reference portion weight x composite energy density (DERIVED_FROM_B2)
- B2: Component deconstruction (shari, neta, nori, sauce)

Author: Sushi AI Research Team
License: Apache 2.0
"""

import argparse
import csv
import json
import os
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import cv2
from ultralytics import YOLO

from sushi_ai.core.class_mapping import load_canonical_private11_mapping
from sushi_ai.portion.calorie import BaselineCalorieEstimator

DEFAULT_MODEL_PATH = "runs/sushi/E11_B_hard_negative_200/weights/best.pt"


def run_baseline_inference(
    image_paths: List[Path],
    model_path: str = DEFAULT_MODEL_PATH,
    baseline_method: str = "B2",
    conf_thresh: float = 0.25,
    iou_thresh: float = 0.50,
    schema_path: Optional[str] = None,
    device: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """
    Executes YOLO E2 detection and baseline calorie estimation across a list of images.
    """
    if not os.path.exists(model_path):
        candidates = [
            str(Path(__file__).resolve().parents[2] / model_path),
            os.path.join("backend", model_path),
        ]
        found = False
        for c in candidates:
            if os.path.exists(c):
                model_path = c
                found = True
                break
        if not found:
            raise FileNotFoundError(f"YOLO model weights not found at: {model_path}")

    # Load YOLO Model
    model = YOLO(model_path)
    canonical_mapping = load_canonical_private11_mapping()
    estimator = BaselineCalorieEstimator(schema_path=schema_path)

    results: List[Dict[str, Any]] = []

    for img_p in image_paths:
        img_id = img_p.name
        img_bgr = cv2.imread(str(img_p))
        if img_bgr is None:
            results.append({
                "image_id": img_id,
                "image_path": str(img_p),
                "status": "IMAGE_CORRUPT_OR_UNREADABLE",
                "summary": {
                    "total_pieces_detected": 0,
                    "total_estimated_weight_g": 0.0,
                    "total_estimated_kcal": None,
                    "baseline_method": baseline_method,
                    "ground_truth_status": "proxy_baseline_heuristic_not_ground_truth",
                },
                "detections": [],
                "warnings": [f"Failed to decode image from '{img_p}'."],
            })
            continue

        # Run YOLO detection
        predict_kwargs: Dict[str, Any] = {"conf": conf_thresh, "verbose": False}
        if device is not None:
            predict_kwargs["device"] = device
        yolo_res = model.predict(img_bgr, **predict_kwargs)

        raw_detections: List[Dict[str, Any]] = []
        res0 = next(iter(yolo_res), None) if yolo_res else None
        boxes = getattr(res0, "boxes", None)
        if boxes is not None and len(boxes) > 0:
            for i in range(len(boxes)):
                xyxy = boxes.xyxy[i].cpu().numpy().tolist()
                cls_idx = int(boxes.cls[i].cpu().numpy())
                conf = float(boxes.conf[i].cpu().numpy())
                model_names = getattr(model, "names", None) or {}
                cls_name = model_names.get(cls_idx, canonical_mapping.get(cls_idx, f"unknown_{cls_idx}"))

                raw_detections.append({
                    "bbox": xyxy,
                    "class_id": cls_idx,
                    "class_name": cls_name,
                    "confidence": conf,
                })

        # Process plate through Baseline Engine
        plate_eval = estimator.estimate_plate(
            detections=raw_detections,
            method=baseline_method,
            iou_threshold=iou_thresh,
        )

        plate_result = {
            "image_id": img_id,
            "image_path": str(img_p),
            "model_checkpoint": model_path,
            "baseline_method": baseline_method,
            "status": "SUCCESS",
            "summary": plate_eval["summary"],
            "detections": plate_eval["detections"],
            "warnings": plate_eval["warnings"],
        }
        results.append(plate_result)

    return results


def export_results_csv(results: List[Dict[str, Any]], csv_path: str):
    """
    Exports plate results to CSV strictly adhering to Section D fields and 3-dimension status tracking.
    """
    fieldnames = [
        "image_id",
        "detected_class",
        "class_id",
        "detection_confidence",
        "estimated_quantity",
        "baseline_method",
        "reference_weight_g",
        "actual_weight_g",
        "estimated_kcal",
        "contribution_to_total_kcal",
        "excluded_from_total",
        "suppression_reason",
        "nutrition_provenance",
        "weight_provenance",
        "validity_status",
        "execution_status",
        "estimate_type",
        "empirical_validation_status",
        "warnings",
    ]

    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for res in results:
            img_id = res["image_id"]
            dets = res.get("detections", [])
            summary = res.get("summary", {})
            b_method = res.get("baseline_method", "B2")
            exec_status = summary.get("execution_status", res.get("status", "SUCCESS"))
            est_type = summary.get("estimate_type", "RECIPE_DERIVED_PROXY")
            emp_status = summary.get("empirical_validation_status", "NOT_VALIDATED_AGAINST_PHYSICAL_GROUND_TRUTH")

            if not dets:
                writer.writerow({
                    "image_id": img_id,
                    "detected_class": "NO_DETECTION",
                    "class_id": -1,
                    "detection_confidence": 0.0,
                    "estimated_quantity": 0,
                    "baseline_method": b_method,
                    "reference_weight_g": None,
                    "actual_weight_g": None,
                    "estimated_kcal": None,
                    "contribution_to_total_kcal": 0.0,
                    "excluded_from_total": False,
                    "suppression_reason": None,
                    "nutrition_provenance": "NONE",
                    "weight_provenance": "NONE",
                    "validity_status": "NO_DETECTION",
                    "execution_status": exec_status,
                    "estimate_type": est_type,
                    "empirical_validation_status": emp_status,
                    "warnings": "; ".join(res.get("warnings", [])),
                })
                continue

            for d in dets:
                writer.writerow({
                    "image_id": img_id,
                    "detected_class": d["detected_class"],
                    "class_id": d["class_id"],
                    "detection_confidence": d["detection_confidence"],
                    "estimated_quantity": d["estimated_quantity"],
                    "baseline_method": d["baseline_method"],
                    "reference_weight_g": d["reference_weight_g"],
                    "actual_weight_g": d["actual_weight_g"],
                    "estimated_kcal": d["estimated_kcal"],
                    "contribution_to_total_kcal": d.get("contribution_to_total_kcal", 0.0),
                    "excluded_from_total": d.get("excluded_from_total", False),
                    "suppression_reason": d.get("suppression_reason"),
                    "nutrition_provenance": d["nutrition_provenance"],
                    "weight_provenance": d["weight_provenance"],
                    "validity_status": d["validity_status"],
                    "execution_status": d.get("execution_status", exec_status),
                    "estimate_type": d.get("estimate_type", est_type),
                    "empirical_validation_status": d.get("empirical_validation_status", emp_status),
                    "warnings": "; ".join(d.get("warnings", [])),
                })


def main():
    parser = argparse.ArgumentParser(
        description="Sushi AI: Baseline Calorie Estimation CLI (Tahap 5E)"
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--image", type=str, help="Path to single sushi image")
    group.add_argument("--images-dir", type=str, help="Path to directory containing sushi images")

    parser.add_argument(
        "--model",
        type=str,
        default=DEFAULT_MODEL_PATH,
        help="Path to YOLOv8n E2 checkpoint (default: runs/sushi/E2_stage2_private11/weights/best.pt)",
    )
    parser.add_argument(
        "--baseline",
        type=str,
        choices=["B0", "B1", "B2"],
        default="B2",
        help="Baseline estimation method: B0 (Direct), B1 (Derived density), B2 (Decomposition) [default: B2]",
    )
    parser.add_argument(
        "--conf",
        type=float,
        default=0.25,
        help="YOLO detection confidence threshold (default: 0.25)",
    )
    parser.add_argument(
        "--iou",
        type=float,
        default=0.50,
        help="NMS overlap suppression threshold (default: 0.50)",
    )
    parser.add_argument(
        "--schema",
        type=str,
        default=None,
        help="Custom path to usda_verified_nutrition_reference.csv",
    )
    parser.add_argument(
        "--output-json",
        type=str,
        default=None,
        help="Optional path to save full results in structured JSON format",
    )
    parser.add_argument(
        "--output-csv",
        type=str,
        default=None,
        help="Optional path to save results in structured CSV format",
    )
    parser.add_argument(
        "--device",
        type=str,
        default=None,
        help="Device to run inference on (e.g. '0', 'cpu')",
    )

    args = parser.parse_args()

    # Gather images
    if args.image:
        p = Path(args.image)
        if not p.exists():
            print(f"[X] Error: Image file '{args.image}' not found.", file=sys.stderr)
            sys.exit(1)
        image_paths = [p]
    else:
        d = Path(args.images_dir)
        if not d.exists() or not d.is_dir():
            print(f"[X] Error: Images directory '{args.images_dir}' not found.", file=sys.stderr)
            sys.exit(1)
        image_paths = sorted([
            f for f in d.iterdir()
            if f.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp")
        ])
        if not image_paths:
            print(f"[!] Warning: No valid image files found in '{args.images_dir}'.", file=sys.stderr)
            sys.exit(0)

    print("=" * 76)
    print(" SUSHI AI: BASELINE CALORIE ESTIMATION ENGINE (TAHAP 5E)")
    print("=" * 76)
    print(f"Model Checkpoint : {args.model}")
    print(f"Baseline Method  : {args.baseline} (B0: Direct, B1: Derived, B2: Decomposition)")
    print(f"Confidence Thresh: {args.conf}")
    print(f"IoU Suppression  : {args.iou}")
    print(f"Images to Process: {len(image_paths)}")
    print("-" * 76)

    results = run_baseline_inference(
        image_paths=image_paths,
        model_path=args.model,
        baseline_method=args.baseline,
        conf_thresh=args.conf,
        iou_thresh=args.iou,
        schema_path=args.schema,
        device=args.device,
    )

    # Print summary table to stdout
    print(f"\n{'Image ID':<35} | {'Pieces':<6} | {'Weight (g)':<10} | {'Est. kcal':<10} | {'Status':<10}")
    print("-" * 76)
    for res in results:
        s = res["summary"]
        w_val = f"{s['total_estimated_weight_g']:.1f}g"
        k_val = f"{s['total_estimated_kcal']:.1f} kcal" if s['total_estimated_kcal'] is not None else "NULL"
        print(f"{res['image_id'][:35]:<35} | {s['total_pieces_detected']:<6} | {w_val:<10} | {k_val:<10} | {res['status']:<10}")

    # Export outputs if requested
    if args.output_json:
        os.makedirs(os.path.dirname(args.output_json) or ".", exist_ok=True)
        with open(args.output_json, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2)
        print(f"\n[+] Full structured JSON saved to: {args.output_json}")

    if args.output_csv:
        os.makedirs(os.path.dirname(args.output_csv) or ".", exist_ok=True)
        export_results_csv(results, args.output_csv)
        print(f"[+] Structured CSV saved to: {args.output_csv}")

    print("\n" + "=" * 76)
    print(" BASELINE ESTIMATION COMPLETE (Non-Empirical Proxy Mode)")
    print("=" * 76)


if __name__ == "__main__":
    main()
