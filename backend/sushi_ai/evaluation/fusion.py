#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
E4 Dual-Model Fusion & Anti-Double-Counting Engine for Sushi AI.
Integrates predictions from Private11 (Dish) detector and Public10 (Topping) detector
using spatial containment analysis and recipe validation rules.
"""

from typing import Any, Dict, List
from sushi_ai.evaluation.geometry import calculate_containment_ratio, calculate_standard_iou
from sushi_ai.evaluation.nutrition import estimate_portion_and_calories
from sushi_ai.evaluation.recipe import RECIPE_COMPATIBILITY_MAP


def run_e4_dual_fusion_inference(
    dish_detections: List[Dict[str, Any]],
    topping_detections: List[Dict[str, Any]],
    containment_thresh: float,
    pixel_ratio: float,
    schema: Dict[str, Dict[str, Any]],
) -> Dict[str, Any]:
    """
    Execute Dual-Model Fusion Logic:
    1. Distinguishes between Standard IoU (Jaccard) and Containment Ratio.
    2. Topping is ONLY subsumed if:
       - Containment Ratio >= containment_thresh, AND
       - Topping class is semantically compatible with the dish recipe.
    3. If topping overlaps spatially but violates recipe rules, it is flagged as 'incompatible_recipe_overlap'.
    4. Anti-Double Counting: Subsumed toppings are NOT added to total plate calories
       because the dish recipe already accounts for standard constituents.
    5. Standalone or incompatible adjacent toppings contribute their individual calorie values.
    """
    plate_summary = {
        "dishes": [],
        "toppings": [],
        "total_weight_g": 0.0,
        "total_kcal": 0.0,
        "subsumed_toppings_count": 0,
        "standalone_toppings_count": 0,
        "incompatible_overlaps_count": 0,
    }

    # Clone detections to avoid mutating caller's dicts
    cloned_toppings = [dict(t) for t in topping_detections]

    # Process all detected private dishes
    for dish in dish_detections:
        d_class = dish["class_name"]
        d_box = dish["bbox"]
        d_conf = dish.get("confidence", 1.0)
        allowed_ingredients = RECIPE_COMPATIBILITY_MAP.get(d_class, set())

        portion = estimate_portion_and_calories(d_class, d_box, pixel_ratio, schema)
        matched_toppings = []
        anomalous_overlaps = []

        # Check all candidate topping detections
        for top in cloned_toppings:
            t_box = top["bbox"]
            t_class = top["class_name"]
            containment_ratio = calculate_containment_ratio(t_box, d_box)
            std_iou = calculate_standard_iou(t_box, d_box)

            if containment_ratio >= containment_thresh:
                if t_class in allowed_ingredients:
                    matched_toppings.append({
                        "class_name": t_class,
                        "confidence": top.get("confidence", 1.0),
                        "containment_ratio": round(containment_ratio, 3),
                        "standard_iou": round(std_iou, 3),
                        "semantic_status": "valid_recipe_ingredient",
                        "calorie_action": "suppressed_subsumed_into_dish",
                    })
                    top["is_subsumed"] = True
                else:
                    anomalous_overlaps.append({
                        "class_name": t_class,
                        "confidence": top.get("confidence", 1.0),
                        "containment_ratio": round(containment_ratio, 3),
                        "standard_iou": round(std_iou, 3),
                        "semantic_status": "incompatible_recipe_overlap",
                        "note": f"{t_class} is not a valid constituent of {d_class}",
                    })
                    top["is_incompatible_overlap"] = True

        plate_summary["dishes"].append({
            "class_name": d_class,
            "confidence": d_conf,
            "bbox": d_box,
            "portion": portion,
            "verified_sub_toppings": matched_toppings,
            "anomalous_overlaps": anomalous_overlaps,
        })
        plate_summary["total_weight_g"] += portion["weight_g"]
        plate_summary["total_kcal"] += portion["kcal"]

    # Process standalone or incompatible toppings
    for top in cloned_toppings:
        if not top.get("is_subsumed", False):
            t_class = top["class_name"]
            t_box = top["bbox"]
            t_portion = estimate_portion_and_calories(t_class, t_box, pixel_ratio, schema)

            is_incompat = top.get("is_incompatible_overlap", False)
            status_label = "incompatible_adjacent_topping" if is_incompat else "standalone_topping"

            plate_summary["toppings"].append({
                "class_name": t_class,
                "confidence": top.get("confidence", 1.0),
                "bbox": t_box,
                "portion": t_portion,
                "status": status_label,
            })
            plate_summary["total_weight_g"] += t_portion["weight_g"]
            plate_summary["total_kcal"] += t_portion["kcal"]

            if is_incompat:
                plate_summary["incompatible_overlaps_count"] += 1
            else:
                plate_summary["standalone_toppings_count"] += 1
        else:
            plate_summary["subsumed_toppings_count"] += 1

    plate_summary["total_weight_g"] = round(plate_summary["total_weight_g"], 2)
    plate_summary["total_kcal"] = round(plate_summary["total_kcal"], 2)
    return plate_summary

