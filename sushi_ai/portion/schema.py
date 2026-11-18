#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SushiPortion-Bench Schema Definitions & Dataset Validation
==========================================================
Defines required columns, view angles, class names, numeric parsing,
and dataset integrity validation routines.

Reusable module for Sushi AI Portion Estimation.
"""

import csv
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

from sushi_ai.core.class_mapping import (
    get_canonical_private11_classes,
    validate_private11_class_name,
)

# Standard 19 required schema columns for SushiPortion-Bench
REQUIRED_COLUMNS: List[str] = [
    "portion_id",
    "session_id",
    "image_id",
    "sushi_class",
    "view_angle",
    "quantity",
    "measured_weight_g",
    "rice_weight_g",
    "topping_weight_g",
    "sauce_weight_g",
    "reconciliation_delta_g",
    "scale_reference",
    "camera_angle",
    "lighting_condition",
    "kcal_per_100g",
    "reference_kcal",
    "nutrition_source",
    "measurement_method",
    "ground_truth_status",
]

# Standard viewing angles
VALID_VIEW_ANGLES: Set[str] = {
    "top_down_90deg",
    "oblique_45deg",
    "side_15deg",
    "horizontal_0deg",
    "overhead",
}
VALID_ANGLES: Set[str] = VALID_VIEW_ANGLES  # Backward-compatible alias

# Empirical & software ground truth statuses
VALID_GROUND_TRUTH_STATUSES: Set[str] = {
    "measurement_recorded",          # Field measurement recorded by operator
    "physical_measurement_verified", # Post-acquisition verified physical measurement
    "nutrition_incomplete",          # Measured physical weight available, calorie reference pending
    "rejected",                      # Flagged / failed integrity criteria
    "synthetic_software_test_only",  # Isolated software pipeline test data
}

# Canonical 11 classes of Private11 read dynamically from canonical mapping
EXPECTED_CLASSES: Set[str] = get_canonical_private11_classes()

# Input feature columns for portion regression
FEATURE_COLS: List[str] = [
    "box_width_px",
    "box_height_px",
    "box_area_px",
    "box_aspect_ratio",
    "norm_center_x",
    "norm_center_y",
    "norm_width",
    "norm_height",
    "norm_area",
    "aruco_detected",
    "crop_mean_r",
    "crop_mean_g",
    "crop_mean_b",
    "crop_mean_h",
    "crop_mean_s",
    "crop_mean_v",
    "crop_edge_density",
]

# Physical metric features when ArUco calibration is available
METRIC_COLS: List[str] = [
    "box_width_mm",
    "box_height_mm",
    "box_area_mm2",
    "volume_semi_ellipsoid_est_mm3",
]


def parse_float(val: Optional[str], default: float = 0.0) -> float:
    """Safely parse a string into float, falling back to default."""
    if val is None:
        return default
    try:
        val_clean = str(val).strip()
        if not val_clean or val_clean.lower() in ("nan", "none", "null", ""):
            return default
        return float(val_clean)
    except ValueError:
        return default


def parse_optional_float(val: Optional[str]) -> Optional[float]:
    """Parse string to float if present and valid; return None if empty/null."""
    if val is None:
        return None
    val_clean = str(val).strip()
    if not val_clean or val_clean.lower() in ("nan", "none", "null", ""):
        return None
    try:
        return float(val_clean)
    except ValueError:
        return None


def validate_portion_dataset(
    csv_path: str,
    images_dir: Optional[str] = None,
    tolerance_g: float = 0.5,
    strict: bool = False,
    allow_empty: bool = False,
) -> Tuple[bool, List[str], List[str]]:
    """
    Validates a SushiPortion-Bench dataset CSV for schema, mass conservation,
    relational integrity, and positive numeric bounds.

    Returns:
        (is_valid, errors, warnings)
    """
    errors: List[str] = []
    warnings: List[str] = []

    file_path = Path(csv_path)
    if not file_path.exists():
        errors.append(f"Target CSV file does not exist: {csv_path}")
        return False, errors, warnings

    rows: List[Dict[str, str]] = []
    with open(file_path, mode="r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames or []

        # 1. Header validation
        missing_cols = [col for col in REQUIRED_COLUMNS if col not in fieldnames]
        if missing_cols:
            errors.append(f"Missing required columns in schema: {missing_cols}")
            return False, errors, warnings

        for i, row in enumerate(reader, start=2):
            first_val = (list(row.values())[0] or "").strip()
            if first_val.startswith("#"):
                continue
            rows.append(row)

    if not rows:
        if allow_empty:
            return True, [], [f"Template '{csv_path}' has valid headers but 0 data rows (ready for operator input)."]
        errors.append("CSV file contains no data rows (empty dataset).")
        return False, errors, warnings

    # Track portion mappings for relational integrity
    portion_sessions: Dict[str, str] = {}
    portion_classes: Dict[str, str] = {}
    portion_weights: Dict[str, float] = {}
    seen_image_ids: Set[str] = set()
    synthetic_count = 0
    verified_count = 0

    for idx, row in enumerate(rows, start=2):
        p_id = row.get("portion_id", "").strip()
        s_id = row.get("session_id", "").strip()
        img_id = row.get("image_id", "").strip()
        s_class = row.get("sushi_class", "").strip()
        gt_status = row.get("ground_truth_status", "").strip()

        # Check required primary keys
        if not p_id:
            errors.append(f"Row {idx}: Missing portion_id")
        if not s_id:
            errors.append(f"Row {idx}: Missing session_id")
        if not img_id:
            errors.append(f"Row {idx}: Missing image_id")
        if not s_class:
            errors.append(f"Row {idx}: Missing sushi_class")

        # Check image uniqueness
        if img_id in seen_image_ids:
            errors.append(f"Row {idx}: Duplicate image_id '{img_id}' detected")
        seen_image_ids.add(img_id)

        # Ground truth status audit
        if gt_status == "synthetic_software_test_only":
            synthetic_count += 1
        elif gt_status == "physical_measurement_verified":
            verified_count += 1
        else:
            warnings.append(
                f"Row {idx}: Unrecognized ground_truth_status '{gt_status}'. "
                "Expected 'synthetic_software_test_only' or 'physical_measurement_verified'."
            )

        # Numeric bounds
        try:
            qty = int(row.get("quantity", "1"))
            if qty < 1:
                errors.append(f"Row {idx}: quantity must be >= 1, got {qty}")
        except ValueError:
            errors.append(f"Row {idx}: Invalid quantity format '{row.get('quantity')}'")

        w_total = parse_float(row.get("measured_weight_g", "0"))
        if w_total <= 0.0:
            errors.append(f"Row {idx}: measured_weight_g must be > 0, got {w_total}")

        # Optional components (can be blank if unmeasured)
        opt_w_rice = parse_optional_float(row.get("rice_weight_g"))
        opt_w_topping = parse_optional_float(row.get("topping_weight_g"))
        opt_w_sauce = parse_optional_float(row.get("sauce_weight_g"))
        opt_kcal_100g = parse_optional_float(row.get("kcal_per_100g"))
        opt_ref_kcal = parse_optional_float(row.get("reference_kcal"))

        # Nutrition check: if components/recipe not yet known, flag INCOMPLETE status
        if opt_kcal_100g is None or opt_ref_kcal is None:
            warnings.append(
                f"Row {idx} (portion '{p_id}'): [INCOMPLETE NUTRITION] reference_kcal or kcal_per_100g left blank. "
                "Pending recipe composition breakdown."
            )
        else:
            if opt_kcal_100g <= 0.0:
                errors.append(f"Row {idx}: kcal_per_100g must be > 0, got {opt_kcal_100g}")
            if opt_ref_kcal <= 0.0:
                errors.append(f"Row {idx}: reference_kcal must be > 0, got {opt_ref_kcal}")

        # Mass conservation check if components are present
        if opt_w_rice is not None and opt_w_topping is not None:
            w_sauce_val = opt_w_sauce if opt_w_sauce is not None else 0.0
            comp_sum = opt_w_rice + opt_w_topping + w_sauce_val
            delta = abs(w_total - comp_sum)
            if delta > tolerance_g:
                msg = (
                    f"Row {idx} (portion '{p_id}'): Mass balance violated! "
                    f"Total={w_total}g vs Rice({opt_w_rice}) + Topping({opt_w_topping}) + Sauce({w_sauce_val}) = {comp_sum:.2f}g "
                    f"(Delta: {delta:.2f}g > tolerance {tolerance_g}g [ASSUMPTION])"
                )
                if strict:
                    errors.append(msg)
                else:
                    warnings.append(msg)

        # Relational integrity across photos of the same portion
        if p_id in portion_sessions:
            if portion_sessions[p_id] != s_id:
                errors.append(
                    f"Row {idx}: portion_id '{p_id}' belongs to multiple session_ids "
                    f"('{portion_sessions[p_id]}' vs '{s_id}'). Group leakage risk!"
                )
        else:
            portion_sessions[p_id] = s_id

        if p_id in portion_classes:
            if portion_classes[p_id] != s_class:
                errors.append(
                    f"Row {idx}: portion_id '{p_id}' has inconsistent sushi_class "
                    f"('{portion_classes[p_id]}' vs '{s_class}')"
                )
        else:
            portion_classes[p_id] = s_class

        if p_id in portion_weights:
            if abs(portion_weights[p_id] - w_total) > 1e-4:
                errors.append(
                    f"Row {idx}: portion_id '{p_id}' has inconsistent measured_weight_g "
                    f"({portion_weights[p_id]}g vs {w_total}g)"
                )
        else:
            portion_weights[p_id] = w_total

        # Image existence check if dir provided
        if images_dir:
            img_path = Path(images_dir) / img_id
            if not img_path.exists():
                errors.append(f"Row {idx}: Image file not found at {img_path}")

    if synthetic_count > 0 and verified_count == 0:
        warnings.append(
            "DATASET NOTICE: 100% of rows are marked as 'synthetic_software_test_only'. "
            "Pipeline validation passed, but physical weights are pending laboratory collection."
        )

    is_valid = len(errors) == 0
    return is_valid, errors, warnings

