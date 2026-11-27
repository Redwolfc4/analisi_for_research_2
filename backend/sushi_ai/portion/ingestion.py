#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Physical Sample Ingestion Quality Gate (Stage 5C.1)
===================================================
Validates newly acquired physical measurements from the laboratory
before they are committed to the empirical research dataset.

Separates checks into:
- HARD FAILURES (Critical errors that block data ingestion):
  * Missing or corrupted image files
  * Duplicate image IDs
  * Invalid sample, portion, or session identities
  * Missing or non-positive measured weight
  * Synthetic test data submitted as physical measurements
  * Non-canonical sushi class names

- WARNINGS / REVIEW REQUIRED (Audits that require notation but DO NOT discard physical data):
  * YOLO model fails to detect sushi or produces low confidence (Never discard valid ground truth!)
  * ArUco marker not detected
  * Photo angle deviates from standardized 3-angle protocol
  * Nutrition reference incomplete (reference_kcal left blank)

Supports 4 official empirical data statuses:
1. `measurement_recorded`       : Operator recorded raw field measurements
2. `physical_measurement_verified`: Checked and verified physical measurement
3. `nutrition_incomplete`       : Physical weight valid, nutrition reference pending
4. `rejected`                   : Hard integrity failure / discard

Reusable module for Sushi AI Data Engineering.
"""

import csv
import os
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

import cv2
import numpy as np

from sushi_ai.core.class_mapping import (
    get_canonical_private11_classes,
    validate_private11_class_name,
)
from sushi_ai.portion.aruco import inspect_aruco_presence
from sushi_ai.portion.schema import (
    VALID_ANGLES,
    VALID_GROUND_TRUTH_STATUSES,
    parse_optional_float,
)


def run_sample_ingestion_check(
    csv_path: str,
    images_dir: str,
    yolo_model_path: Optional[str] = None,
    tolerance_g: float = 0.5,
    conf_threshold: float = 0.25,
) -> Tuple[str, List[str], List[str], Dict]:
    """
    Validates physical sample ingestion integrity against canonical Private11 definitions.
    Status can be: 'READY', 'WARNING', 'BLOCKED', or 'EMPTY_TEMPLATE'.
    """
    hard_failures: List[str] = []
    warnings: List[str] = []
    canonical_classes = get_canonical_private11_classes()

    stats: Dict = {
        "total_rows": 0,
        "unique_portions": 0,
        "unique_sessions": 0,
        "verified_images": 0,
        "corrupt_or_missing_images": 0,
        "yolo_detected_count": 0,
        "yolo_missed_count": 0,
        "aruco_detected_count": 0,
        "incomplete_nutrition_count": 0,
        "complete_deconstruction_count": 0,
        "status_distribution": {
            "measurement_recorded": 0,
            "physical_measurement_verified": 0,
            "nutrition_incomplete": 0,
            "rejected": 0,
            "synthetic_software_test_only": 0,
            "other": 0,
        },
    }

    csv_file = Path(csv_path)
    if not csv_file.exists():
        candidates = [
            Path(__file__).resolve().parents[2] / csv_path,
            Path("backend") / csv_path,
        ]
        for c in candidates:
            if c.exists():
                csv_file = c
                break

    if not csv_file.exists():
        hard_failures.append(f"CSV file not found: {csv_path}")
        return "BLOCKED", hard_failures, warnings, stats

    rows = []
    with open(csv_file, mode="r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for idx, r in enumerate(reader, start=2):
            first_val = (list(r.values())[0] or "").strip()
            if first_val.startswith("#"):
                continue
            rows.append((idx, r))

    stats["total_rows"] = len(rows)

    if len(rows) == 0:
        return (
            "EMPTY_TEMPLATE",
            [],
            [f"CSV '{csv_path}' is a clean template with 0 data rows. Ready for laboratory data input."],
            stats,
        )

    # Optional YOLO model loading for visual quality check
    yolo_model = None
    if yolo_model_path and os.path.exists(yolo_model_path):
        try:
            from ultralytics import YOLO

            yolo_model = YOLO(yolo_model_path)
        except Exception as e:
            warnings.append(f"Could not load YOLO model for visual pre-check: {e}")

    portion_to_rows: Dict[str, List[Tuple[int, Dict]]] = {}
    seen_images: Set[str] = set()

    for idx, row in rows:
        p_id = row.get("portion_id", "").strip()
        s_id = row.get("session_id", "").strip()
        img_id = row.get("image_id", "").strip()
        s_cls = row.get("sushi_class", "").strip()
        v_angle = row.get("view_angle", "").strip()
        gt_status = row.get("ground_truth_status", "").strip()

        # Update status distribution
        if gt_status in stats["status_distribution"]:
            stats["status_distribution"][gt_status] += 1
        else:
            stats["status_distribution"]["other"] += 1

        # -------------------------------------------------------------
        # 1. HARD FAILURE: Identity & Metadata
        # -------------------------------------------------------------
        if not p_id or not s_id or not img_id:
            hard_failures.append(
                f"Row {idx}: Primary identity missing (portion_id='{p_id}', session_id='{s_id}', image_id='{img_id}')"
            )

        # -------------------------------------------------------------
        # 2. HARD FAILURE: Canonical Class Audit (Private11)
        # -------------------------------------------------------------
        if not s_cls:
            hard_failures.append(f"Row {idx}: sushi_class is empty!")
        elif not validate_private11_class_name(s_cls):
            hard_failures.append(
                f"Row {idx}: Unknown sushi_class '{s_cls}'! Must be one of canonical Private11: {sorted(canonical_classes)}"
            )

        # -------------------------------------------------------------
        # 3. HARD FAILURE: Ground Truth Status Integrity
        # -------------------------------------------------------------
        if gt_status == "synthetic_software_test_only":
            hard_failures.append(f"Row {idx}: REJECTED! Found synthetic_software_test_only in physical ingestion pipeline!")
        elif gt_status == "rejected":
            hard_failures.append(f"Row {idx}: Sample is explicitly marked as 'rejected'. Cannot ingest into clean dataset.")
        elif gt_status not in VALID_GROUND_TRUTH_STATUSES:
            hard_failures.append(
                f"Row {idx}: Invalid ground_truth_status '{gt_status}'. Expected one of {sorted(VALID_GROUND_TRUTH_STATUSES)}"
            )
        elif gt_status == "measurement_recorded":
            warnings.append(
                f"Row {idx} (portion '{p_id}'): Status is 'measurement_recorded' (pending laboratory verification audit)."
            )

        # -------------------------------------------------------------
        # 4. HARD FAILURE: Duplicate Image ID
        # -------------------------------------------------------------
        if img_id in seen_images:
            hard_failures.append(f"Row {idx}: Duplicate image_id '{img_id}' detected!")
        seen_images.add(img_id)

        # -------------------------------------------------------------
        # 5. HARD FAILURE vs WARNING: Measured Weight Sanity
        # -------------------------------------------------------------
        w_tot = parse_optional_float(row.get("measured_weight_g"))
        if w_tot is None:
            hard_failures.append(f"Row {idx}: measured_weight_g is missing or invalid.")
        elif w_tot <= 0.0:
            hard_failures.append(f"Row {idx}: measured_weight_g must be positive (>0), got {w_tot}g")
        elif w_tot < 10.0 or w_tot > 250.0:
            warnings.append(
                f"Row {idx}: measured_weight_g = {w_tot}g is outside typical sushi portion range [10g - 250g]. Review required."
            )

        # Quantity check
        try:
            qty = int(row.get("quantity", "1"))
            if qty < 1:
                hard_failures.append(f"Row {idx}: quantity must be >= 1, got {qty}")
        except ValueError:
            hard_failures.append(f"Row {idx}: quantity '{row.get('quantity')}' is not a valid integer")

        # -------------------------------------------------------------
        # 6. WARNING: Component Mass Balance & Incomplete Nutrition
        # -------------------------------------------------------------
        w_rice = parse_optional_float(row.get("rice_weight_g"))
        w_top = parse_optional_float(row.get("topping_weight_g"))
        w_sauce = parse_optional_float(row.get("sauce_weight_g"))

        if w_rice is not None and w_top is not None and w_tot is not None:
            stats["complete_deconstruction_count"] += 1
            sauce_val = w_sauce if w_sauce is not None else 0.0
            comp_sum = w_rice + w_top + sauce_val
            delta = abs(w_tot - comp_sum)
            if delta > tolerance_g:
                warnings.append(
                    f"Row {idx} (portion '{p_id}'): [REVIEW REQUIRED] Mass reconciliation discrepancy: "
                    f"Total={w_tot}g vs Rice({w_rice}) + Topping({w_top}) + Sauce({sauce_val}) = {comp_sum:.2f}g "
                    f"(Delta: {delta:.2f}g > tolerance {tolerance_g}g [ASSUMPTION])"
                )

        k100 = parse_optional_float(row.get("kcal_per_100g"))
        ref_k = parse_optional_float(row.get("reference_kcal"))
        if k100 is None or ref_k is None:
            stats["incomplete_nutrition_count"] += 1
            warnings.append(
                f"Row {idx} (portion '{p_id}'): [NUTRITION INCOMPLETE] reference_kcal is blank. "
                "Physical weight remains fully valid for portion regression."
            )

        # -------------------------------------------------------------
        # 7. HARD FAILURE: Image Existence & Integrity
        # -------------------------------------------------------------
        img_path = Path(images_dir) / img_id
        if not img_path.exists():
            hard_failures.append(f"Row {idx}: Image file '{img_id}' not found in directory '{images_dir}'")
            stats["corrupt_or_missing_images"] += 1
        else:
            img_bgr = cv2.imread(str(img_path))
            if img_bgr is None:
                hard_failures.append(f"Row {idx}: Corrupt image file! Failed to decode '{img_id}'")
                stats["corrupt_or_missing_images"] += 1
            else:
                stats["verified_images"] += 1
                h, w = img_bgr.shape[:2]
                if w < 640 or h < 480:
                    warnings.append(f"Row {idx}: Low image resolution ({w}x{h}) for '{img_id}'. Minimum 640x480 recommended.")

                # ArUco marker check (WARNING only, not hard failure)
                has_aruco = inspect_aruco_presence(img_bgr)
                if has_aruco:
                    stats["aruco_detected_count"] += 1
                else:
                    if v_angle in ("top_down_90deg", "oblique_45deg"):
                        warnings.append(
                            f"Row {idx}: [REVIEW REQUIRED] ArUco 50mm marker not detected in image '{img_id}' (view: {v_angle})"
                        )

                # YOLO model check (WARNING only - Never discard valid physical data!)
                if yolo_model is not None:
                    res = yolo_model.predict(img_bgr, conf=conf_threshold, verbose=False)
                    res0 = next(iter(res), None) if res else None
                    boxes = getattr(res0, "boxes", None)
                    if boxes is None or len(boxes) == 0:
                        stats["yolo_missed_count"] += 1
                        warnings.append(
                            f"Row {idx}: [REVIEW REQUIRED] YOLO model detected 0 objects in image '{img_id}'. "
                            "Physical sample is PRESERVED; verify visual framing or lighting."
                        )
                    else:
                        stats["yolo_detected_count"] += 1
                        top_conf = float(boxes.conf[0].cpu().numpy())
                        if top_conf < 0.40:
                            warnings.append(
                                f"Row {idx}: [LOW CONFIDENCE] Top detection confidence is {top_conf:.2f} (< 0.40) in image '{img_id}'."
                            )

        portion_to_rows.setdefault(p_id, []).append((idx, row))

    stats["unique_portions"] = len(portion_to_rows)
    stats["unique_sessions"] = len({r.get("session_id") for _, r in rows})

    # -------------------------------------------------------------
    # 8. Relational Consistency across Multi-Angle Photos of Portion
    # -------------------------------------------------------------
    for p_id, p_items in portion_to_rows.items():
        sessions = {r.get("session_id", "").strip() for _, r in p_items}
        if len(sessions) > 1:
            hard_failures.append(f"Portion '{p_id}' is split across multiple sessions: {sessions} (Leakage risk!)")

        classes = {r.get("sushi_class", "").strip() for _, r in p_items}
        if len(classes) > 1:
            hard_failures.append(f"Portion '{p_id}' has inconsistent classes: {classes}")

        weights = {parse_optional_float(r.get("measured_weight_g")) for _, r in p_items}
        if len(weights) > 1:
            hard_failures.append(f"Portion '{p_id}' has conflicting measured_weight_g values across its images: {weights}")

        angles = [r.get("view_angle", "").strip() for _, r in p_items]
        if len(p_items) != 3:
            warnings.append(
                f"Portion '{p_id}' has {len(p_items)} images (expected 3 standardized angles: 90deg, 45deg, 15deg). Recorded angles: {angles}"
            )

    # Determine final gateway status
    if hard_failures:
        final_status = "BLOCKED"
    elif warnings:
        final_status = "WARNING"
    else:
        final_status = "READY"

    return final_status, hard_failures, warnings, stats
