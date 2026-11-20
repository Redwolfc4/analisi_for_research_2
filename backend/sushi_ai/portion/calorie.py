#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sushi Calorie Estimation & Baseline Engine (Tahap 5E)
=====================================================
Implements Baselines B0, B1, and B2 for image-based sushi calorie estimation
using verified USDA FoodData Central and MEXT nutritional references.

Baselines:
- B0: Direct piece calorie lookup from complete dish surveys (FNDDS / MEXT)
- B1: Reference portion mass multiplied by composite energy density (DERIVED_FROM_B2)
- B2: Component-wise deconstruction (shari, neta, nori, sauce)

Author: Sushi AI Research Team
License: Apache 2.0
"""

import csv
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union
import numpy as np
import pandas as pd

from sushi_ai.core.class_mapping import (
    get_canonical_private11_classes,
    validate_private11_class_name,
)
from sushi_ai.portion.regression import compute_portion_metrics

def _find_default_schema_path() -> Path:
    candidates = [
        Path(__file__).resolve().parents[2] / "data/schemas/usda_verified_nutrition_reference.csv",
        Path("backend/data/schemas/usda_verified_nutrition_reference.csv"),
        Path("data/schemas/usda_verified_nutrition_reference.csv"),
    ]
    for c in candidates:
        if c.exists():
            return c
    return candidates[0]

DEFAULT_SCHEMA_PATH = _find_default_schema_path()

# Standard composite densities (kcal / 100g) derived analytically from B2 component recipes
# Strictly aligned with the 11 canonical classes of Private11
USDA_KCAL_PER_100G: Dict[str, float] = {
    "aburi_salmon_nigiri": 162.12,       # ID 0 (Nasi 20g@130kcal + Salmon 14g@208kcal)
    "aburi_salmon_nigiri_mayo": 216.63,  # ID 1 (Nasi 20g + Salmon 14g + Mayo 4g@680kcal)
    "corn_mayo_gunkan": 190.00,          # ID 2 (Nasi 19g + Jagung 11g + Nori 2g + Mayo 4g)
    "gunkan_nori": 152.77,               # ID 3 (Component/Ambiguous nori cup base)
    "kani_nigiri": 121.53,               # ID 4 (Nasi 20g + Surimi 13g@95kcal + Nori 1g)
    "kani_salad_inari": 210.13,          # ID 5 (Nasi 24g + Inari 16g@270kcal + Kani 8g + Mayo 4g)
    "kappa_maki": 107.33,                # ID 6 (Nasi 12g + Timun 5g@15kcal + Nori 1g@297kcal)
    "tamago_kani_uramaki": 134.53,       # ID 7 (Nasi 18g + Tamago 6g@154kcal + Kani 5g + Nori 1g)
    "tamago_maki": 146.37,               # ID 8 (Nasi 12g + Tamago 6g + Nori 1g)
    "tamago_nigiri": 145.13,             # ID 9 (Nasi 20g + Tamago 17g + Nori 1g)
    "tobiko_gunkan": 144.69,             # ID 10 (Nasi 19g + Tobiko 15g@143kcal + Nori 2g)
    # Legacy aliases retained for backward-compatibility with regression test fixtures
    "salmon_nigiri": 142.0,
    "tuna_nigiri": 109.0,
    "ebi_nigiri": 99.0,
    "tako_nigiri": 82.0,
    "inari_sushi": 185.0,
}
DEFAULT_KCAL_PER_100G: float = 145.0


def calculate_iou_bbox(box1: Sequence[float], box2: Sequence[float]) -> float:
    """Calculate standard Intersection over Union (IoU) between two [x1, y1, x2, y2] boxes."""
    x1 = max(box1[0], box2[0])
    y1 = max(box1[1], box2[1])
    x2 = min(box1[2], box2[2])
    y2 = min(box1[3], box2[3])

    inter_w = max(0.0, x2 - x1)
    inter_h = max(0.0, y2 - y1)
    inter_area = inter_w * inter_h

    area1 = max(0.0, (box1[2] - box1[0]) * (box1[3] - box1[1]))
    area2 = max(0.0, (box2[2] - box2[0]) * (box2[3] - box2[1]))
    union_area = area1 + area2 - inter_area

    if union_area <= 0.0:
        return 0.0
    return inter_area / union_area


def calculate_containment(child_box: Sequence[float], parent_box: Sequence[float]) -> float:
    """
    Calculate containment ratio of child_box inside parent_box:
    Containment = Area(child INTERSECT parent) / Area(child)
    """
    x1 = max(child_box[0], parent_box[0])
    y1 = max(child_box[1], parent_box[1])
    x2 = min(child_box[2], parent_box[2])
    y2 = min(child_box[3], parent_box[3])

    inter_w = max(0.0, x2 - x1)
    inter_h = max(0.0, y2 - y1)
    inter_area = inter_w * inter_h

    child_area = max(0.0, (child_box[2] - child_box[0]) * (child_box[3] - child_box[1]))
    if child_area <= 0.0:
        return 0.0
    return inter_area / child_area


class BaselineCalorieEstimator:
    """
    Core Baseline Engine for Sushi AI (Stage 5E).
    Supports methods B0, B1, and B2 with rigorous provenance tracking.
    """

    def __init__(self, schema_path: Optional[Union[str, Path]] = None):
        path = Path(schema_path) if schema_path else DEFAULT_SCHEMA_PATH
        if not path.exists():
            # Fallback check relative to workspace
            candidate = Path(__file__).resolve().parent.parent.parent / "data/schemas/usda_verified_nutrition_reference.csv"
            if candidate.exists():
                path = candidate

        self.schema_path = path
        self.reference_data: Dict[str, Dict[str, Any]] = {}
        self._load_schema()

    def _load_schema(self):
        if not self.schema_path.exists():
            return

        with open(self.schema_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                cls_name = row["canonical_class"].strip()
                def parse_f(key: str) -> Optional[float]:
                    val = row.get(key, "").strip()
                    if not val or val.lower() in ("none", "null", ""):
                        return None
                    try:
                        return float(val)
                    except ValueError:
                        return None

                self.reference_data[cls_name] = {
                    "class_id": int(row.get("class_id", -1)),
                    "canonical_class": cls_name,
                    "shari_weight_g": parse_f("shari_weight_g") or 0.0,
                    "topping_weight_g": parse_f("topping_weight_g") or 0.0,
                    "nori_weight_g": parse_f("nori_weight_g") or 0.0,
                    "sauce_weight_g": parse_f("sauce_weight_g") or 0.0,
                    "total_weight_g": parse_f("total_weight_g") or 0.0,
                    "weight_provenance": row.get("weight_provenance", "UNVERIFIED_PORTION_ASSUMPTION"),
                    "fdc_id_shari": row.get("fdc_id_shari", ""),
                    "shari_kcal_100g": parse_f("shari_kcal_100g") or 130.0,
                    "fdc_id_topping": row.get("fdc_id_topping", ""),
                    "topping_name": row.get("topping_name", ""),
                    "topping_kcal_100g": parse_f("topping_kcal_100g") or 0.0,
                    "fdc_id_nori": row.get("fdc_id_nori", ""),
                    "nori_kcal_100g": parse_f("nori_kcal_100g") or 297.0,
                    "fdc_id_sauce": row.get("fdc_id_sauce", ""),
                    "sauce_name": row.get("sauce_name", ""),
                    "sauce_kcal_100g": parse_f("sauce_kcal_100g") or 0.0,
                    "b2_calculated_kcal": parse_f("b2_calculated_kcal"),
                    "b1_composite_density_kcal_100g": parse_f("b1_composite_density_kcal_100g"),
                    "b0_direct_kcal": parse_f("b0_direct_kcal"),
                    "nutrition_provenance": row.get("nutrition_provenance", "RECIPE_DERIVED_PROXY"),
                    "validity_status": row.get("validity_status", "RECIPE_DERIVED_PROXY"),
                    "notes": row.get("notes", ""),
                }

    def calculate_piece_energy(
        self, class_name: str, method: str = "B2"
    ) -> Tuple[Optional[float], str, str, str, Dict[str, Any]]:
        """
        Calculates energy for a single piece under baseline method B0, B1, or B2.

        Returns:
            (estimated_kcal, nutrition_provenance, weight_provenance, validity_status, details_dict)
        """
        cls_clean = class_name.strip()
        if cls_clean not in self.reference_data:
            return (
                None,
                "REFERENCE_UNAVAILABLE",
                "UNVERIFIED_PORTION_ASSUMPTION",
                "REFERENCE_UNAVAILABLE",
                {"error": f"Class '{cls_clean}' not found in verified nutrition schema"},
            )

        ref = self.reference_data[cls_clean]
        w_prov = ref["weight_provenance"]

        if method == "B0":
            b0_val = ref["b0_direct_kcal"]
            if b0_val is None:
                return (
                    None,
                    "REFERENCE_UNAVAILABLE",
                    w_prov,
                    "REFERENCE_UNAVAILABLE",
                    {"error": f"Direct complete-dish reference unavailable for '{cls_clean}'"},
                )
            return (
                round(b0_val, 2),
                "FNDDS_OR_MEXT_DIRECT_SURVEY",
                w_prov,
                "VERIFIED_COMPARABLE_REFERENCE",
                {"piece_kcal": b0_val, "method": "B0"},
            )

        elif method == "B2":
            w_shari = ref["shari_weight_g"]
            k_shari = ref["shari_kcal_100g"]
            w_top = ref["topping_weight_g"]
            k_top = ref["topping_kcal_100g"]
            w_nori = ref["nori_weight_g"]
            k_nori = ref["nori_kcal_100g"]
            w_sauce = ref["sauce_weight_g"]
            k_sauce = ref["sauce_kcal_100g"]

            e_shari = w_shari * (k_shari / 100.0)
            e_top = w_top * (k_top / 100.0)
            e_nori = w_nori * (k_nori / 100.0)
            e_sauce = w_sauce * (k_sauce / 100.0)
            e_total = e_shari + e_top + e_nori + e_sauce

            details = {
                "method": "B2",
                "shari_kcal": round(e_shari, 2),
                "topping_kcal": round(e_top, 2),
                "nori_kcal": round(e_nori, 2),
                "sauce_kcal": round(e_sauce, 2),
                "total_weight_g": ref["total_weight_g"],
            }
            return (
                round(e_total, 2),
                "RECIPE_DERIVED_PROXY",
                w_prov,
                ref["validity_status"],
                details,
            )

        elif method == "B1":
            w_tot = ref["total_weight_g"]
            rho_comp = ref["b1_composite_density_kcal_100g"]
            if rho_comp is None or w_tot <= 0.0:
                return (
                    None,
                    "REFERENCE_UNAVAILABLE",
                    w_prov,
                    "REFERENCE_UNAVAILABLE",
                    {"error": f"Composite density unavailable for '{cls_clean}'"},
                )
            e_total = w_tot * (rho_comp / 100.0)
            details = {
                "method": "B1",
                "composite_density_kcal_100g": rho_comp,
                "total_weight_g": w_tot,
                "dependency_note": "DERIVED_FROM_B2",
            }
            return (
                round(e_total, 2),
                "DERIVED_FROM_B2",
                w_prov,
                ref["validity_status"],
                details,
            )

        else:
            raise ValueError(f"Unknown baseline method '{method}'. Must be one of B0, B1, B2.")

    def estimate_plate(
        self,
        detections: List[Dict[str, Any]],
        method: str = "B2",
        iou_threshold: float = 0.50,
        # Note: 0.40 is a heuristic containment threshold, documented as such and
        # not yet proven scientifically optimal across all imaging angles.
        gunkan_containment_threshold: float = 0.40,
    ) -> Dict[str, Any]:
        """
        Executes end-to-end overlap resolution, anti-double-counting, and baseline calorie estimation.

        Inputs:
            detections: List of detection dicts:
                [{'bbox': [x1, y1, x2, y2], 'class_name': str, 'confidence': float, 'class_id': Optional[int]}]

        Returns:
            Structured plate dictionary conforming to Section D requirements.
        """
        warnings: List[str] = []
        estimate_type = "REFERENCE_BASED_ESTIMATE" if method == "B0" else "RECIPE_DERIVED_PROXY"
        empirical_validation_status = "NOT_VALIDATED_AGAINST_PHYSICAL_GROUND_TRUTH"

        if not detections:
            return {
                "summary": {
                    "total_pieces_detected": 0,
                    "total_estimated_weight_g": 0.0,
                    "total_estimated_kcal": 0.0,
                    "baseline_method": method,
                    "execution_status": "SUCCESS",
                    "estimate_type": estimate_type,
                    "empirical_validation_status": empirical_validation_status,
                    "has_unverified_assumptions": False,
                    "has_missing_references": False,
                    "ground_truth_status": "proxy_baseline_heuristic_not_ground_truth",
                },
                "detections": [],
                "warnings": ["No sushi detections passed confidence threshold."],
            }

        # 1. Non-Maximum Suppression (Overlapping Duplicate Filter)
        gunkan_dish_classes = {"corn_mayo_gunkan", "tobiko_gunkan"}
        sorted_dets = sorted(detections, key=lambda d: d.get("confidence", 0.0), reverse=True)
        kept_dets: List[Dict[str, Any]] = []

        for det in sorted_dets:
            b_curr = det["bbox"]
            cls_curr = det["class_name"].strip()
            is_dup = False
            for kept in kept_dets:
                b_kept = kept["bbox"]
                cls_kept = kept["class_name"].strip()

                # Exempt gunkan_nori vs gunkan dishes from duplicate suppression
                # so the dedicated containment/subsumption logic can track and subsume it properly
                if (cls_curr == "gunkan_nori" and cls_kept in gunkan_dish_classes) or (
                    cls_kept == "gunkan_nori" and cls_curr in gunkan_dish_classes
                ):
                    continue

                iou = calculate_iou_bbox(b_curr, b_kept)
                if iou >= iou_threshold:
                    is_dup = True
                    warnings.append(
                        f"Duplicate bounding box suppressed (IoU={iou:.2f} >= {iou_threshold}) "
                        f"for class '{det['class_name']}'."
                    )
                    break
            if not is_dup:
                kept_dets.append(dict(det))

        # 2. Hierarchical Component Resolution: gunkan_nori
        gunkan_dish_classes = {"corn_mayo_gunkan", "tobiko_gunkan"}
        final_pieces: List[Dict[str, Any]] = []

        for idx, det in enumerate(kept_dets):
            cls_name = det["class_name"].strip()
            bbox = det["bbox"]
            conf = float(det.get("confidence", 0.0))

            if cls_name == "gunkan_nori":
                # Check if it is contained within any gunkan dish detection
                is_subsumed = False
                for other in kept_dets:
                    if other["class_name"] in gunkan_dish_classes:
                        cont_ratio = calculate_containment(bbox, other["bbox"])
                        if cont_ratio >= gunkan_containment_threshold:
                            is_subsumed = True
                            warnings.append(
                                f"Detection {idx+1}: gunkan_nori (containment={cont_ratio:.2f} >= {gunkan_containment_threshold}) "
                                f"subsumed into '{other['class_name']}'. Calorie double-counting prevented."
                            )
                            break
                if is_subsumed:
                    final_pieces.append({
                        "detection_id": idx + 1,
                        "detected_class": cls_name,
                        "class_id": det.get("class_id", 3),
                        "detection_confidence": round(conf, 4),
                        "bbox_xyxy": [round(float(v), 2) for v in bbox],
                        "estimated_quantity": 0,
                        "baseline_method": method,
                        "reference_weight_g": 22.0,
                        "actual_weight_g": None,
                        "estimated_kcal": None,
                        "contribution_to_total_kcal": 0.0,
                        "excluded_from_total": True,
                        "suppression_reason": "SUBSUMED_INTO_GUNKAN_DISH",
                        "nutrition_provenance": "SUBSUMED_COMPONENT",
                        "weight_provenance": "AMBIGUOUS_COMPONENT",
                        "validity_status": "AMBIGUOUS_COMPONENT",
                        "execution_status": "SUCCESS",
                        "estimate_type": estimate_type,
                        "empirical_validation_status": empirical_validation_status,
                        "warnings": ["Subsumed into gunkan dish; excluded from plate calorie sum."],
                    })
                    continue
                else:
                    # Isolated gunkan_nori detection
                    warnings.append(
                        f"Detection {idx+1}: Isolated gunkan_nori detected! Marked as AMBIGUOUS_COMPONENT; "
                        "excluded from dining portion count."
                    )
                    final_pieces.append({
                        "detection_id": idx + 1,
                        "detected_class": cls_name,
                        "class_id": det.get("class_id", 3),
                        "detection_confidence": round(conf, 4),
                        "bbox_xyxy": [round(float(v), 2) for v in bbox],
                        "estimated_quantity": 0,
                        "baseline_method": method,
                        "reference_weight_g": 22.0,
                        "actual_weight_g": None,
                        "estimated_kcal": None,
                        "contribution_to_total_kcal": 0.0,
                        "excluded_from_total": True,
                        "suppression_reason": "ISOLATED_AMBIGUOUS_COMPONENT",
                        "nutrition_provenance": "AMBIGUOUS_COMPONENT",
                        "weight_provenance": "AMBIGUOUS_COMPONENT",
                        "validity_status": "AMBIGUOUS_COMPONENT",
                        "execution_status": "SUCCESS",
                        "estimate_type": estimate_type,
                        "empirical_validation_status": empirical_validation_status,
                        "warnings": ["Isolated gunkan_nori component excluded from plate calorie sum."],
                    })
                    continue

            # Standard dish piece
            kcal, n_prov, w_prov, v_stat, details = self.calculate_piece_energy(cls_name, method=method)
            ref = self.reference_data.get(cls_name, {})
            w_ref = ref.get("total_weight_g", 0.0)

            piece_warnings = []
            if conf < 0.40:
                piece_warnings.append(f"Low detection confidence ({conf:.2f} < 0.40). Review required.")
            if kcal is None:
                piece_warnings.append(f"Calorie reference unavailable under method {method}; value set to null.")

            final_pieces.append({
                "detection_id": idx + 1,
                "detected_class": cls_name,
                "class_id": det.get("class_id", ref.get("class_id", -1)),
                "detection_confidence": round(conf, 4),
                "bbox_xyxy": [round(float(v), 2) for v in bbox],
                "estimated_quantity": 1,
                "baseline_method": method,
                "reference_weight_g": w_ref if w_ref > 0 else None,
                "actual_weight_g": None,
                "estimated_kcal": kcal,
                "contribution_to_total_kcal": round(kcal, 2) if kcal is not None else 0.0,
                "excluded_from_total": False,
                "suppression_reason": None,
                "nutrition_provenance": n_prov,
                "weight_provenance": w_prov,
                "validity_status": v_stat,
                "execution_status": "SUCCESS",
                "estimate_type": estimate_type,
                "empirical_validation_status": empirical_validation_status,
                "warnings": piece_warnings,
            })

        # Summary calculations
        valid_pieces = [p for p in final_pieces if p["estimated_quantity"] > 0]
        total_pieces = len(valid_pieces)
        total_weight = sum((p["reference_weight_g"] or 0.0) for p in valid_pieces)

        has_null_kcal = any(p["estimated_kcal"] is None for p in valid_pieces)
        if total_pieces == 0:
            if any(p["validity_status"] == "AMBIGUOUS_COMPONENT" for p in final_pieces):
                total_kcal = None
                warnings.append("Plate total kcal set to null because only isolated ambiguous components were detected.")
            else:
                total_kcal = 0.0
        elif has_null_kcal:
            total_kcal = None
            warnings.append("Plate total kcal set to null because one or more pieces lacked a valid nutrition reference.")
        else:
            total_kcal = round(sum((p["estimated_kcal"] or 0.0) for p in valid_pieces), 2)

        return {
            "summary": {
                "total_pieces_detected": total_pieces,
                "total_estimated_weight_g": round(total_weight, 2),
                "total_estimated_kcal": total_kcal,
                "baseline_method": method,
                "execution_status": "SUCCESS",
                "estimate_type": estimate_type,
                "empirical_validation_status": empirical_validation_status,
                "has_unverified_assumptions": any(p["weight_provenance"] == "UNVERIFIED_PORTION_ASSUMPTION" for p in valid_pieces),
                "has_missing_references": has_null_kcal,
                "ground_truth_status": "proxy_baseline_heuristic_not_ground_truth",
            },
            "detections": final_pieces,
            "warnings": warnings,
        }


def compute_calorie_predictions(
    df: pd.DataFrame,
    pred_weights: np.ndarray,
) -> Tuple[pd.DataFrame, Dict[str, float], Dict[str, float], List[Dict]]:
    """
    Computes predicted calories based on predicted weights and USDA densities.
    (Retained for regression pipeline compatibility).
    """
    df = df.copy()
    pred_weights = np.maximum(5.0, np.array(pred_weights, dtype=float))
    df["pred_weight_g"] = pred_weights

    densities = [
        USDA_KCAL_PER_100G.get(s_cls, DEFAULT_KCAL_PER_100G)
        for s_cls in df["sushi_class"]
    ]
    df["kcal_density_100g"] = densities
    df["pred_kcal"] = df["pred_weight_g"] * (df["kcal_density_100g"] / 100.0)

    if "target_kcal" in df.columns and not df["target_kcal"].isna().all() and (df["target_kcal"] > 0).any():
        df["true_kcal"] = df["target_kcal"].values
    else:
        df["true_kcal"] = df["target_weight_g"].values * (df["kcal_density_100g"] / 100.0)

    w_metrics = compute_portion_metrics(df["target_weight_g"].values, df["pred_weight_g"].values)
    cal_metrics = compute_portion_metrics(df["true_kcal"].values, df["pred_kcal"].values)

    class_summary = []
    for s_cls, group in df.groupby("sushi_class"):
        c_w = compute_portion_metrics(group["target_weight_g"].values, group["pred_weight_g"].values)
        c_cal = compute_portion_metrics(group["true_kcal"].values, group["pred_kcal"].values)
        class_summary.append({
            "sushi_class": s_cls,
            "samples": len(group),
            "weight_mae_g": c_w["mae"],
            "weight_mape_pct": c_w["mape"],
            "cal_mae_kcal": c_cal["mae"],
            "cal_mape_pct": c_cal["mape"],
            "cal_bias_kcal": c_cal["bias"],
        })

    return df, w_metrics, cal_metrics, class_summary
