#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Nutrition and Portion Estimation Engine for Sushi AI.
Computes geometric volume estimates and maps them through USDA FoodData Central
proxy nutritional values. Note: These represent proxy baseline heuristics,
not empirical laboratory ground truth.
"""

import csv
from pathlib import Path
from typing import Any, Dict, List, Sequence, Union


def load_nutrition_schema(schema_path: Union[str, Path]) -> Dict[str, Dict[str, Any]]:
    """
    Load nutritional metadata schema CSV into a structured dictionary keyed by class_name.
    """
    schema_path = Path(schema_path)
    if not schema_path.exists():
        candidates = [
            Path(__file__).resolve().parents[2] / schema_path,
            Path("backend") / schema_path,
        ]
        if "data" in schema_path.parts:
            idx = schema_path.parts.index("data")
            subpath = Path(*schema_path.parts[idx:])
            candidates.append(Path(__file__).resolve().parents[2] / subpath)
            candidates.append(Path("backend") / subpath)
        for c in candidates:
            if c.exists():
                schema_path = c
                break

    if not schema_path.exists():
        raise FileNotFoundError(f"Nutrition schema not found: {schema_path}")

    schema: Dict[str, Dict[str, Any]] = {}
    with open(schema_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            schema[row["class_name"]] = {
                "class_id": int(row["class_id"]),
                "dataset_origin": row["dataset_origin"],
                "semantic_level": row["semantic_level"],
                "data_origin_level": row.get("data_origin_level", "unknown"),
                "ground_truth_status": row.get("ground_truth_status", "proxy_baseline"),
                "ref_weight_g": float(row["reference_weight_per_piece_g"]),
                "density_g_cm3": float(row["density_g_cm3"]),
                "usda_fdc_id": row["usda_fdc_id"],
                "kcal_per_100g": float(row["energy_kcal_per_100g"]),
                "estimated_kcal_per_piece": float(row["estimated_kcal_per_piece"]),
                "shari_ratio": float(row["shari_ratio_pct"]) / 100.0,
                "topping_ratio": float(row["topping_ratio_pct"]) / 100.0,
                "other_ratio": float(row["other_ratio_pct"]) / 100.0,
            }
    return schema


def estimate_portion_and_calories(
    dish_class: str,
    bbox_pixels: Sequence[Union[int, float]],
    pixel_to_mm_ratio: float,
    schema: Dict[str, Dict[str, Any]],
) -> Dict[str, Any]:
    """
    Estimate piece weight (grams) and energy (kcal) from 2D bounding box geometry
    and USDA density/energy reference parameters.
    """
    if dish_class not in schema:
        return {
            "weight_g": 34.0,
            "kcal": 50.0,
            "shari_g": 20.0,
            "topping_g": 14.0,
            "other_g": 0.0,
            "usda_fdc_id": "UNKNOWN",
            "data_origin_level": "fallback_default",
        }

    item_meta = schema[dish_class]
    w_px = abs(bbox_pixels[2] - bbox_pixels[0])
    h_px = abs(bbox_pixels[3] - bbox_pixels[1])

    # Convert pixel dimensions to centimeters
    w_cm = (w_px * pixel_to_mm_ratio) / 10.0
    h_cm = (h_px * pixel_to_mm_ratio) / 10.0

    # Quasi-ellipsoidal volume formula: V = alpha * (pi/4) * w * h * depth
    depth_cm = min(w_cm, h_cm) * 0.75
    volume_cm3 = (3.14159 / 4.0) * w_cm * h_cm * depth_cm * 0.72

    # Mass = Density * Volume
    estimated_weight = volume_cm3 * item_meta["density_g_cm3"]
    ref_w = item_meta["ref_weight_g"]
    # Clamp to reasonable physical bounds [0.5x, 1.5x reference weight]
    clamped_weight = max(ref_w * 0.5, min(ref_w * 1.5, estimated_weight))

    # Energy = Weight * (kcal / 100g)
    estimated_kcal = clamped_weight * (item_meta["kcal_per_100g"] / 100.0)

    return {
        "weight_g": round(clamped_weight, 2),
        "kcal": round(estimated_kcal, 2),
        "shari_g": round(clamped_weight * item_meta["shari_ratio"], 2),
        "topping_g": round(clamped_weight * item_meta["topping_ratio"], 2),
        "other_g": round(clamped_weight * item_meta["other_ratio"], 2),
        "usda_fdc_id": item_meta["usda_fdc_id"],
        "data_origin_level": item_meta["data_origin_level"],
    }

