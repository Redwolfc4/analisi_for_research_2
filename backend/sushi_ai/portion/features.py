#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sushi Portion Feature Extraction & Image Descriptors
====================================================
Extracts geometric, metric-scaled, color (HSV/RGB), and texture (Canny)
features from sushi images for portion weight and calorie regression.

Reusable module for Sushi AI Feature Engineering.
"""

import math
from typing import Dict, List, Optional
import cv2
import numpy as np

from sushi_ai.portion.aruco import detect_aruco_scale


def extract_crop_descriptors(crop: np.ndarray) -> Dict[str, float]:
    """
    Extracts photometric color (mean RGB, HSV) and texture (Canny edge density)
    descriptors from a cropped bounding box region.
    """
    if crop.size == 0 or crop.shape[0] < 2 or crop.shape[1] < 2:
        return {
            "crop_mean_r": 0.0,
            "crop_mean_g": 0.0,
            "crop_mean_b": 0.0,
            "crop_mean_h": 0.0,
            "crop_mean_s": 0.0,
            "crop_mean_v": 0.0,
            "crop_edge_density": 0.0,
        }

    # BGR to RGB & HSV
    rgb = cv2.cvtColor(crop, cv2.COLOR_BGR2RGB)
    hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)

    mean_rgb = rgb.mean(axis=(0, 1))
    mean_hsv = hsv.mean(axis=(0, 1))

    # Canny edge density
    gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(gray, 50, 150)
    edge_density = float(np.count_nonzero(edges)) / float(edges.size)

    return {
        "crop_mean_r": float(mean_rgb[0]),
        "crop_mean_g": float(mean_rgb[1]),
        "crop_mean_b": float(mean_rgb[2]),
        "crop_mean_h": float(mean_hsv[0]),
        "crop_mean_s": float(mean_hsv[1]),
        "crop_mean_v": float(mean_hsv[2]),
        "crop_edge_density": edge_density,
    }


def extract_features_from_image(
    model,
    img_bgr: np.ndarray,
    metadata_row: Dict[str, str],
    marker_length_mm: float = 50.0,
    conf_threshold: float = 0.25,
) -> List[Dict]:
    """
    Runs YOLO detection, ArUco metric scaling, and feature extraction on one image.
    Ground truth weights are isolated strictly into target fields.
    """
    img_h, img_w = img_bgr.shape[:2]

    # Detect ArUco marker
    aruco_detected, px_per_mm = detect_aruco_scale(img_bgr, marker_length_mm)

    # Run YOLO detection
    results = model.predict(img_bgr, conf=conf_threshold, verbose=False)
    if not results or len(results[0].boxes) == 0:
        return []

    r = results[0]
    names = getattr(model, "names", {})
    extracted_rows = []

    for box in r.boxes:
        xyxy = box.xyxy[0].cpu().numpy()
        conf = float(box.conf[0].cpu().numpy())
        cls_id = int(box.cls[0].cpu().numpy())
        cls_name = names.get(cls_id, f"class_{cls_id}")

        x1, y1, x2, y2 = float(xyxy[0]), float(xyxy[1]), float(xyxy[2]), float(xyxy[3])
        w_px = max(1.0, x2 - x1)
        h_px = max(1.0, y2 - y1)
        area_px = w_px * h_px
        aspect_ratio = w_px / h_px

        norm_cx = (x1 + x2) / (2.0 * img_w)
        norm_cy = (y1 + y2) / (2.0 * img_h)
        norm_w = w_px / img_w
        norm_h = h_px / img_h
        norm_area = norm_w * norm_h

        # Metric dimensions via ArUco
        if aruco_detected and not math.isnan(px_per_mm) and px_per_mm > 0:
            w_mm = w_px / px_per_mm
            h_mm = h_px / px_per_mm
            area_mm2 = area_px / (px_per_mm**2)
            # Semi-ellipsoid estimation: V = (pi/6) * L * W * H_est
            h_est_mm = min(w_mm, h_mm) * 0.6
            vol_est_mm3 = (math.pi / 6.0) * w_mm * h_mm * h_est_mm
        else:
            w_mm = float("nan")
            h_mm = float("nan")
            area_mm2 = float("nan")
            vol_est_mm3 = float("nan")

        # Crop visual features
        x1_int, y1_int = max(0, int(x1)), max(0, int(y1))
        x2_int, y2_int = min(img_w, int(x2)), min(img_h, int(y2))
        crop = img_bgr[y1_int:y2_int, x1_int:x2_int]
        crop_desc = extract_crop_descriptors(crop)

        row_dict = {
            "portion_id": metadata_row.get("portion_id", ""),
            "session_id": metadata_row.get("session_id", ""),
            "image_id": metadata_row.get("image_id", ""),
            "view_angle": metadata_row.get("view_angle", ""),
            "quantity": int(metadata_row.get("quantity", 1)),
            "sushi_class": metadata_row.get("sushi_class", ""),
            "detected_class_id": cls_id,
            "detected_class_name": cls_name,
            "detection_conf": conf,
            "box_x1_px": x1,
            "box_y1_px": y1,
            "box_x2_px": x2,
            "box_y2_px": y2,
            "box_width_px": w_px,
            "box_height_px": h_px,
            "box_area_px": area_px,
            "box_aspect_ratio": aspect_ratio,
            "norm_center_x": norm_cx,
            "norm_center_y": norm_cy,
            "norm_width": norm_w,
            "norm_height": norm_h,
            "norm_area": norm_area,
            "aruco_detected": int(aruco_detected),
            "px_per_mm": px_per_mm,
            "box_width_mm": w_mm,
            "box_height_mm": h_mm,
            "box_area_mm2": area_mm2,
            "volume_semi_ellipsoid_est_mm3": vol_est_mm3,
            **crop_desc,
            # Target labels (separated for regression supervision)
            "target_weight_g": float(metadata_row.get("measured_weight_g", 0.0)),
            "target_rice_g": float(metadata_row.get("rice_weight_g", 0.0) or 0.0),
            "target_topping_g": float(metadata_row.get("topping_weight_g", 0.0) or 0.0),
            "target_sauce_g": float(metadata_row.get("sauce_weight_g", 0.0) or 0.0),
            "target_kcal": float(metadata_row.get("reference_kcal", 0.0) or 0.0),
            "ground_truth_status": metadata_row.get("ground_truth_status", ""),
        }
        extracted_rows.append(row_dict)

    return extracted_rows


def generate_synthetic_features(metadata_rows: List[Dict[str, str]]) -> List[Dict]:
    """Generates synthetic feature rows matching the schema for pipeline dry-run testing."""
    results = []
    for r in metadata_rows:
        w_tgt = float(r.get("measured_weight_g", 35.0))
        est_vol = (w_tgt / 1.1) * 1000.0
        w_mm = 65.0 + np.random.normal(0, 2.0)
        h_mm = 30.0 + np.random.normal(0, 1.5)
        px_per_mm = 8.5
        w_px = w_mm * px_per_mm
        h_px = h_mm * px_per_mm

        results.append(
            {
                "portion_id": r.get("portion_id", ""),
                "session_id": r.get("session_id", ""),
                "image_id": r.get("image_id", ""),
                "view_angle": r.get("view_angle", "top_down_90deg"),
                "quantity": int(r.get("quantity", 1)),
                "sushi_class": r.get("sushi_class", "salmon_nigiri"),
                "detected_class_id": 0,
                "detected_class_name": r.get("sushi_class", "salmon_nigiri"),
                "detection_conf": 0.92,
                "box_x1_px": 200.0,
                "box_y1_px": 250.0,
                "box_x2_px": 200.0 + w_px,
                "box_y2_px": 250.0 + h_px,
                "box_width_px": w_px,
                "box_height_px": h_px,
                "box_area_px": w_px * h_px,
                "box_aspect_ratio": w_px / h_px,
                "norm_center_x": 0.5,
                "norm_center_y": 0.5,
                "norm_width": w_px / 1920.0,
                "norm_height": h_px / 1080.0,
                "norm_area": (w_px * h_px) / (1920.0 * 1080.0),
                "aruco_detected": 1,
                "px_per_mm": px_per_mm,
                "box_width_mm": w_mm,
                "box_height_mm": h_mm,
                "box_area_mm2": w_mm * h_mm,
                "volume_semi_ellipsoid_est_mm3": est_vol,
                "crop_mean_r": 210.0,
                "crop_mean_g": 120.0,
                "crop_mean_b": 80.0,
                "crop_mean_h": 15.0,
                "crop_mean_s": 180.0,
                "crop_mean_v": 200.0,
                "crop_edge_density": 0.12,
                "target_weight_g": w_tgt,
                "target_rice_g": float(r.get("rice_weight_g", 21.0) or 0.0),
                "target_topping_g": float(r.get("topping_weight_g", 14.0) or 0.0),
                "target_sauce_g": float(r.get("sauce_weight_g", 0.0) or 0.0),
                "target_kcal": float(r.get("reference_kcal", 55.0) or 0.0),
                "ground_truth_status": r.get("ground_truth_status", "synthetic_software_test_only"),
            }
        )
    return results

