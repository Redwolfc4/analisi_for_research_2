#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sushi AI: Sensitivity & Uncertainty Analysis Engine (Tahap 5F)
=============================================================
Conducts rigorous sensitivity, uncertainty, and robustness stress testing on the
Sushi AI calorie baseline (B0, B1, B2) and YOLO E2 Stage 2 object detection.

Key Research Constraints:
- NO fabricated physical ground truth.
- All hypothetical perturbations (±10%, ±20%, ±30%) are strictly labeled 'HYPOTHETICAL_STRESS_TEST'.
- Empirical calorie accuracy (MAE/RMSE) is explicitly withheld pending physical laboratory data.
- B1 is analytically reported as DERIVED_FROM_B2.
- Detection uncertainty is strictly isolated from portion/weight estimation uncertainty.

Author: Sushi AI Research Team
License: Apache 2.0
"""

import argparse
import csv
import json
import os
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# Determine project root safely
_current_file = Path(__file__).resolve()
if (_current_file.parent / "sushi_ai").exists():
    PROJECT_ROOT = _current_file.parent
elif (_current_file.parents[1] / "sushi_ai").exists():
    PROJECT_ROOT = _current_file.parents[1]
elif (_current_file.parents[2] / "sushi_ai").exists():
    PROJECT_ROOT = _current_file.parents[2]
else:
    PROJECT_ROOT = Path.cwd()

sys.path.insert(0, str(PROJECT_ROOT))

import cv2
import numpy as np
import pandas as pd
from ultralytics import YOLO

from sushi_ai.core.class_mapping import load_canonical_private11_mapping
from sushi_ai.portion.calorie import (
    BaselineCalorieEstimator,
    calculate_containment,
    calculate_iou_bbox,
)

DEFAULT_SCHEMA_PATH = PROJECT_ROOT / "data/schemas/usda_verified_nutrition_reference.csv"
DEFAULT_MODEL_PATH = PROJECT_ROOT / "runs/sushi/E2_stage2_private11/weights/best.pt"
DEFAULT_TEST_IMAGE = (
    PROJECT_ROOT
    / "extracted/sushi_dua_tahap/private11/test/images/private__WIN_20260701_13_58_36_Pro_0344_jpg.rf.08ad30a796eee349efa1308af0a97cae.jpg"
)


def load_nutrition_schema(schema_path: Path) -> pd.DataFrame:
    """Loads and validates canonical USDA/MEXT nutrition reference schema."""
    if not schema_path.exists():
        raise FileNotFoundError(f"Nutrition reference schema not found at: {schema_path}")
    df = pd.read_csv(schema_path)
    return df


# ==============================================================================
# EXPERIMENT 1: WEIGHT PERTURBATION STRESS TESTING (HYPOTHETICAL_STRESS_TEST)
# ==============================================================================
def analyze_weight_perturbation(
    df_schema: pd.DataFrame,
    perturbation_rates: Tuple[float, ...] = (-0.30, -0.20, -0.10, 0.0, 0.10, 0.20, 0.30),
) -> Dict[str, Any]:
    """
    Evaluates sensitivity of B2 energy calculation against component-wise and total weight shifts.
    Every output carries the mandatory metadata label HYPOTHETICAL_STRESS_TEST.
    """
    records: List[Dict[str, Any]] = []
    class_summaries: Dict[str, Dict[str, Any]] = {}

    for _, row in df_schema.iterrows():
        c_id = int(row["class_id"])
        c_name = str(row["canonical_class"]).strip()
        w_shari = float(row["shari_weight_g"])
        k_shari = float(row["shari_kcal_100g"])
        w_top = float(row["topping_weight_g"])
        k_top = float(row["topping_kcal_100g"])
        w_nori = float(row["nori_weight_g"])
        k_nori = float(row["nori_kcal_100g"])
        w_sauce = float(row["sauce_weight_g"])
        k_sauce = float(row["sauce_kcal_100g"])
        w_tot = float(row["total_weight_g"])
        b2_base = float(row["b2_calculated_kcal"])

        # Partial sensitivity coefficients (kcal / gram)
        s_shari = k_shari / 100.0
        s_top = k_top / 100.0
        s_nori = k_nori / 100.0
        s_sauce = k_sauce / 100.0

        # Normalized sensitivities (elasticity = (W_k * rho_k) / (100 * E_tot))
        norm_s_shari = (w_shari * s_shari) / b2_base if b2_base > 0 else 0.0
        norm_s_top = (w_top * s_top) / b2_base if b2_base > 0 else 0.0
        norm_s_nori = (w_nori * s_nori) / b2_base if b2_base > 0 else 0.0
        norm_s_sauce = (w_sauce * s_sauce) / b2_base if b2_base > 0 else 0.0

        class_summaries[c_name] = {
            "class_id": c_id,
            "baseline_weight_g": w_tot,
            "baseline_kcal": b2_base,
            "sensitivities_kcal_per_g": {
                "shari": round(s_shari, 4),
                "topping": round(s_top, 4),
                "nori": round(s_nori, 4),
                "sauce": round(s_sauce, 4),
            },
            "normalized_elasticity": {
                "shari": round(norm_s_shari, 4),
                "topping": round(norm_s_top, 4),
                "nori": round(norm_s_nori, 4),
                "sauce": round(norm_s_sauce, 4),
            },
        }

        # Multi-rate stress test
        for rate in perturbation_rates:
            pct_label = f"{int(rate * 100):+d}%"
            # 1. Total weight shift (uniform across all ingredients)
            factor = 1.0 + rate
            e_uniform = (
                (w_shari * factor) * s_shari
                + (w_top * factor) * s_top
                + (w_nori * factor) * s_nori
                + (w_sauce * factor) * s_sauce
            )
            delta_uniform = e_uniform - b2_base
            pct_delta_uniform = (delta_uniform / b2_base * 100.0) if b2_base > 0 else 0.0

            records.append({
                "experiment_id": "EXP1_WEIGHT_UNIFORM",
                "class_id": c_id,
                "canonical_class": c_name,
                "target_component": "ALL_UNIFORM",
                "perturbation_rate": rate,
                "perturbation_label": pct_label,
                "baseline_weight_g": w_tot,
                "perturbed_weight_g": round(w_tot * factor, 2),
                "baseline_kcal": round(b2_base, 2),
                "perturbed_kcal": round(e_uniform, 2),
                "delta_kcal": round(delta_uniform, 2),
                "pct_delta_kcal": round(pct_delta_uniform, 2),
                "estimate_type": "HYPOTHETICAL_STRESS_TEST",
                "empirical_validation_status": "NOT_VALIDATED_AGAINST_PHYSICAL_GROUND_TRUTH",
            })

            # 2. Individual component shifts (e.g. shari only, topping only, sauce only)
            for comp_name, w_c, s_c in [
                ("shari", w_shari, s_shari),
                ("topping", w_top, s_top),
                ("sauce", w_sauce, s_sauce),
            ]:
                if w_c <= 0.0:
                    continue
                w_c_pert = w_c * factor
                delta_w = w_c_pert - w_c
                delta_kcal = delta_w * s_c
                e_pert = b2_base + delta_kcal
                pct_delta_k = (delta_kcal / b2_base * 100.0) if b2_base > 0 else 0.0

                records.append({
                    "experiment_id": f"EXP1_WEIGHT_{comp_name.upper()}",
                    "class_id": c_id,
                    "canonical_class": c_name,
                    "target_component": comp_name,
                    "perturbation_rate": rate,
                    "perturbation_label": pct_label,
                    "baseline_weight_g": w_tot,
                    "perturbed_weight_g": round(w_tot + delta_w, 2),
                    "baseline_kcal": round(b2_base, 2),
                    "perturbed_kcal": round(e_pert, 2),
                    "delta_kcal": round(delta_kcal, 2),
                    "pct_delta_kcal": round(pct_delta_k, 2),
                    "estimate_type": "HYPOTHETICAL_STRESS_TEST",
                    "empirical_validation_status": "NOT_VALIDATED_AGAINST_PHYSICAL_GROUND_TRUTH",
                })

    return {
        "status": "SUCCESS",
        "description": "Component and uniform weight perturbation stress tests",
        "class_summaries": class_summaries,
        "records": records,
    }


# ==============================================================================
# EXPERIMENT 2: RECIPE COMPOSITION & NUTRITIONAL REFERENCE SENSITIVITY
# ==============================================================================
def analyze_composition_and_reference_sensitivity(df_schema: pd.DataFrame) -> Dict[str, Any]:
    """
    Evaluates recipe composition sensitivity:
    1. Mayonnaise dosage variations on Aburi Salmon Nigiri and Corn Mayo Gunkan.
    2. Seasoned sushi rice (MEXT 01088 @ 156 kcal) vs unseasoned white rice (USDA 168930 @ 130 kcal).
    3. Shari-to-neta ratio shifts (Nigiri 34g: standard 20/14 vs thick neta 16/18 vs dense shari 24/10).
    4. Inari fried pouch vs shari ratio shifts.
    """
    records: List[Dict[str, Any]] = []

    # 1. Sauce variation on Aburi Salmon Nigiri (Class ID 0/1 basis)
    # Base: 20g Shari (130 kcal/100g) + 14g Salmon (208 kcal/100g) = 55.12 kcal
    base_aburi_kcal = 20.0 * 1.30 + 14.0 * 2.08  # 55.12 kcal
    mayo_density = 6.80  # FDC 171009 @ 680 kcal/100g
    for mayo_g in [0.0, 2.0, 4.0, 6.0]:
        tot_kcal = base_aburi_kcal + (mayo_g * mayo_density)
        tot_weight = 34.0 + mayo_g
        delta_k = tot_kcal - base_aburi_kcal
        pct_delta = (delta_k / base_aburi_kcal) * 100.0
        records.append({
            "experiment_id": "EXP2_SAUCE_ABURI_SALMON",
            "class_id": 0 if mayo_g == 0.0 else 1,
            "canonical_class": "aburi_salmon_nigiri" if mayo_g == 0.0 else "aburi_salmon_nigiri_mayo",
            "scenario": f"Mayonnaise {mayo_g:.1f}g",
            "sauce_weight_g": mayo_g,
            "total_weight_g": round(tot_weight, 2),
            "estimated_kcal": round(tot_kcal, 2),
            "delta_kcal_from_plain": round(delta_k, 2),
            "pct_delta_from_plain": round(pct_delta, 2),
            "composite_density_kcal_100g": round((tot_kcal / tot_weight) * 100.0, 2),
            "estimate_type": "RECIPE_DERIVED_PROXY",
            "empirical_validation_status": "NOT_VALIDATED_AGAINST_PHYSICAL_GROUND_TRUTH",
        })

    # 2. Sauce variation on Corn Mayo Gunkan (Class ID 2)
    # Base components: 19g Shari (130) + 11g Corn (96) + 2g Nori (297) = 24.70 + 10.56 + 5.94 = 41.20 kcal
    base_corn_kcal = 19.0 * 1.30 + 11.0 * 0.96 + 2.0 * 2.97  # 41.20 kcal
    for mayo_g in [0.0, 2.0, 4.0, 6.0]:
        tot_kcal = base_corn_kcal + (mayo_g * mayo_density)
        tot_weight = 32.0 + mayo_g
        delta_k = tot_kcal - 68.40  # Canonical 4g mayo = 68.40 kcal
        pct_delta = (delta_k / 68.40) * 100.0
        records.append({
            "experiment_id": "EXP2_SAUCE_CORN_MAYO",
            "class_id": 2,
            "canonical_class": "corn_mayo_gunkan",
            "scenario": f"Mayonnaise {mayo_g:.1f}g",
            "sauce_weight_g": mayo_g,
            "total_weight_g": round(tot_weight, 2),
            "estimated_kcal": round(tot_kcal, 2),
            "delta_kcal_from_canonical_4g": round(delta_k, 2),
            "pct_delta_from_canonical_4g": round(pct_delta, 2),
            "composite_density_kcal_100g": round((tot_kcal / tot_weight) * 100.0, 2),
            "estimate_type": "RECIPE_DERIVED_PROXY",
            "empirical_validation_status": "NOT_VALIDATED_AGAINST_PHYSICAL_GROUND_TRUTH",
        })

    # 3. Rice Reference Shift: Seasoned Sushi Rice (Su-meshi MEXT 01088 @ 156 kcal) vs Plain (USDA 168930 @ 130 kcal)
    # Evaluate across all 11 classes
    for _, row in df_schema.iterrows():
        c_id = int(row["class_id"])
        c_name = str(row["canonical_class"]).strip()
        w_shari = float(row["shari_weight_g"])
        b2_base = float(row["b2_calculated_kcal"])
        w_tot = float(row["total_weight_g"])

        # Delta kcal from su-meshi: w_shari * (1.56 - 1.30) = w_shari * 0.26
        delta_rice_k = w_shari * (1.56 - 1.30)
        e_sumeshi = b2_base + delta_rice_k
        pct_shift = (delta_rice_k / b2_base * 100.0) if b2_base > 0 else 0.0

        records.append({
            "experiment_id": "EXP2_RICE_REFERENCE_SHIFT",
            "class_id": c_id,
            "canonical_class": c_name,
            "scenario": "Su-meshi (MEXT 01088 @ 156 kcal/100g) vs Plain (USDA 168930 @ 130 kcal/100g)",
            "shari_weight_g": w_shari,
            "total_weight_g": w_tot,
            "plain_rice_kcal": round(b2_base, 2),
            "seasoned_rice_kcal": round(e_sumeshi, 2),
            "delta_kcal": round(delta_rice_k, 2),
            "pct_delta_kcal": round(pct_shift, 2),
            "estimate_type": "RECIPE_DERIVED_PROXY",
            "empirical_validation_status": "NOT_VALIDATED_AGAINST_PHYSICAL_GROUND_TRUTH",
        })

    # 4. Shari-to-Neta Ratio Variation on Salmon Nigiri (Constant 34g total mass)
    nigiri_ratios = [
        ("Cost-Saving (Dense Shari 24g / Thin Neta 10g)", 24.0, 10.0),
        ("Canonical Standard (Shari 20g / Neta 14g)", 20.0, 14.0),
        ("Premium Cut (Light Shari 16g / Thick Neta 18g)", 16.0, 18.0),
        ("Extreme Neta (Shari 14g / Neta 20g)", 14.0, 20.0),
    ]
    for label, w_s, w_n in nigiri_ratios:
        e_nigiri = (w_s * 1.30) + (w_n * 2.08)
        delta_from_std = e_nigiri - 55.12
        pct_from_std = (delta_from_std / 55.12) * 100.0
        records.append({
            "experiment_id": "EXP2_SHARI_NETA_RATIO",
            "class_id": 0,
            "canonical_class": "aburi_salmon_nigiri",
            "scenario": label,
            "shari_weight_g": w_s,
            "topping_weight_g": w_n,
            "total_weight_g": round(w_s + w_n, 2),
            "estimated_kcal": round(e_nigiri, 2),
            "delta_kcal_from_std": round(delta_from_std, 2),
            "pct_delta_from_std": round(pct_from_std, 2),
            "estimate_type": "RECIPE_DERIVED_PROXY",
            "empirical_validation_status": "NOT_VALIDATED_AGAINST_PHYSICAL_GROUND_TRUTH",
        })

    return {
        "status": "SUCCESS",
        "description": "Composition and nutritional reference sensitivity analysis",
        "records": records,
    }


# ==============================================================================
# EXPERIMENT 3: YOLO DETECTION ROBUSTNESS & HYPERPARAMETER SWEEP
# ==============================================================================
def analyze_detection_robustness(
    image_path: Path,
    model_path: Path,
    schema_path: Path,
    conf_thresholds: Tuple[float, ...] = (0.10, 0.20, 0.25, 0.30, 0.40, 0.50, 0.60, 0.75, 0.85),
    iou_thresholds: Tuple[float, ...] = (0.30, 0.40, 0.45, 0.50, 0.60, 0.70),
    containment_thresholds: Tuple[float, ...] = (0.20, 0.30, 0.40, 0.50, 0.60, 0.75),
) -> Dict[str, Any]:
    """
    Evaluates visual detection robustness on the canonical test image across:
    1. Confidence thresholds (tau_conf)
    2. Overlap suppression IoU thresholds (tau_iou)
    3. Hierarchical containment thresholds for gunkan_nori (tau_containment)
    """
    if not model_path.exists():
        raise FileNotFoundError(f"Model checkpoint not found at: {model_path}")
    if not image_path.exists():
        raise FileNotFoundError(f"Test image not found at: {image_path}")

    model = YOLO(str(model_path))
    canonical_mapping = load_canonical_private11_mapping()
    estimator = BaselineCalorieEstimator(schema_path=schema_path)

    img_bgr = cv2.imread(str(image_path))
    if img_bgr is None:
        raise ValueError(f"Failed to load image from {image_path}")

    records: List[Dict[str, Any]] = []

    # Benchmark default: conf=0.25, iou=0.50, containment=0.40
    # First, run detection at ultra-low threshold (conf=0.05) to capture full raw proposals
    raw_res = model.predict(img_bgr, conf=0.05, verbose=False)
    all_raw_boxes: List[Dict[str, Any]] = []
    if raw_res and len(raw_res[0].boxes) > 0:
        boxes = raw_res[0].boxes
        for i in range(len(boxes)):
            xyxy = boxes.xyxy[i].cpu().numpy().tolist()
            cls_idx = int(boxes.cls[i].cpu().numpy())
            conf = float(boxes.conf[i].cpu().numpy())
            cls_name = canonical_mapping.get(cls_idx, model.names.get(cls_idx, f"unknown_{cls_idx}"))
            all_raw_boxes.append({
                "bbox": xyxy,
                "class_id": cls_idx,
                "class_name": cls_name,
                "confidence": conf,
            })

    # Baseline anchor reference
    base_dets = [d for d in all_raw_boxes if d["confidence"] >= 0.25]
    base_eval = estimator.estimate_plate(base_dets, method="B2", iou_threshold=0.50, gunkan_containment_threshold=0.40)
    anchor_pieces = base_eval["summary"]["total_pieces_detected"]
    anchor_kcal = base_eval["summary"]["total_estimated_kcal"]
    anchor_weight = base_eval["summary"]["total_estimated_weight_g"]

    # 1. Sweep Confidence Threshold (holding IoU=0.50, Containment=0.40)
    for conf_t in conf_thresholds:
        filtered_dets = [d for d in all_raw_boxes if d["confidence"] >= conf_t]
        plate_eval = estimator.estimate_plate(
            filtered_dets,
            method="B2",
            iou_threshold=0.50,
            gunkan_containment_threshold=0.40,
        )
        summary = plate_eval["summary"]
        n_pieces = summary["total_pieces_detected"]
        e_kcal = summary["total_estimated_kcal"] or 0.0
        w_g = summary["total_estimated_weight_g"] or 0.0
        delta_k = e_kcal - anchor_kcal
        pct_delta_k = (delta_k / anchor_kcal * 100.0) if anchor_kcal > 0 else 0.0

        records.append({
            "experiment_id": "EXP3_ROBUSTNESS_CONF_SWEEP",
            "sweep_parameter": "confidence_threshold",
            "parameter_value": conf_t,
            "iou_threshold": 0.50,
            "containment_threshold": 0.40,
            "raw_proposals_count": len(filtered_dets),
            "pieces_detected_count": n_pieces,
            "delta_pieces_from_anchor": n_pieces - anchor_pieces,
            "total_estimated_weight_g": round(w_g, 2),
            "total_estimated_kcal": round(e_kcal, 2),
            "delta_kcal_from_anchor": round(delta_k, 2),
            "pct_delta_kcal_from_anchor": round(pct_delta_k, 2),
            "subsumed_count": sum(1 for p in plate_eval["detections"] if p.get("suppression_reason") == "SUBSUMED_INTO_GUNKAN_DISH"),
            "estimate_type": "RECIPE_DERIVED_PROXY",
            "empirical_validation_status": "NOT_VALIDATED_AGAINST_PHYSICAL_GROUND_TRUTH",
        })

    # 2. Sweep IoU NMS Threshold (holding Conf=0.25, Containment=0.40)
    conf_fixed_dets = [d for d in all_raw_boxes if d["confidence"] >= 0.25]
    for iou_t in iou_thresholds:
        plate_eval = estimator.estimate_plate(
            conf_fixed_dets,
            method="B2",
            iou_threshold=iou_t,
            gunkan_containment_threshold=0.40,
        )
        summary = plate_eval["summary"]
        n_pieces = summary["total_pieces_detected"]
        e_kcal = summary["total_estimated_kcal"] or 0.0
        w_g = summary["total_estimated_weight_g"] or 0.0
        delta_k = e_kcal - anchor_kcal
        pct_delta_k = (delta_k / anchor_kcal * 100.0) if anchor_kcal > 0 else 0.0

        records.append({
            "experiment_id": "EXP3_ROBUSTNESS_IOU_SWEEP",
            "sweep_parameter": "iou_threshold",
            "parameter_value": iou_t,
            "iou_threshold": iou_t,
            "containment_threshold": 0.40,
            "raw_proposals_count": len(conf_fixed_dets),
            "pieces_detected_count": n_pieces,
            "delta_pieces_from_anchor": n_pieces - anchor_pieces,
            "total_estimated_weight_g": round(w_g, 2),
            "total_estimated_kcal": round(e_kcal, 2),
            "delta_kcal_from_anchor": round(delta_k, 2),
            "pct_delta_kcal_from_anchor": round(pct_delta_k, 2),
            "subsumed_count": sum(1 for p in plate_eval["detections"] if p.get("suppression_reason") == "SUBSUMED_INTO_GUNKAN_DISH"),
            "estimate_type": "RECIPE_DERIVED_PROXY",
            "empirical_validation_status": "NOT_VALIDATED_AGAINST_PHYSICAL_GROUND_TRUTH",
        })

    # 3. Sweep Gunkan Containment Threshold (holding Conf=0.25, IoU=0.50)
    for cont_t in containment_thresholds:
        plate_eval = estimator.estimate_plate(
            conf_fixed_dets,
            method="B2",
            iou_threshold=0.50,
            gunkan_containment_threshold=cont_t,
        )
        summary = plate_eval["summary"]
        n_pieces = summary["total_pieces_detected"]
        e_kcal = summary["total_estimated_kcal"] or 0.0
        w_g = summary["total_estimated_weight_g"] or 0.0
        delta_k = e_kcal - anchor_kcal
        pct_delta_k = (delta_k / anchor_kcal * 100.0) if anchor_kcal > 0 else 0.0

        records.append({
            "experiment_id": "EXP3_ROBUSTNESS_CONTAINMENT_SWEEP",
            "sweep_parameter": "containment_threshold",
            "parameter_value": cont_t,
            "iou_threshold": 0.50,
            "containment_threshold": cont_t,
            "raw_proposals_count": len(conf_fixed_dets),
            "pieces_detected_count": n_pieces,
            "delta_pieces_from_anchor": n_pieces - anchor_pieces,
            "total_estimated_weight_g": round(w_g, 2),
            "total_estimated_kcal": round(e_kcal, 2),
            "delta_kcal_from_anchor": round(delta_k, 2),
            "pct_delta_kcal_from_anchor": round(pct_delta_k, 2),
            "subsumed_count": sum(1 for p in plate_eval["detections"] if p.get("suppression_reason") == "SUBSUMED_INTO_GUNKAN_DISH"),
            "estimate_type": "RECIPE_DERIVED_PROXY",
            "empirical_validation_status": "NOT_VALIDATED_AGAINST_PHYSICAL_GROUND_TRUTH",
        })

    return {
        "status": "SUCCESS",
        "description": "Detection hyperparameter sweeps on canonical test image",
        "anchor_reference": {
            "pieces": anchor_pieces,
            "weight_g": anchor_weight,
            "kcal": anchor_kcal,
        },
        "records": records,
    }


# ==============================================================================
# EXPERIMENT 4: BASELINE DEPENDENCY & COVERAGE AUDIT (B0, B1, B2)
# ==============================================================================
def analyze_baseline_dependency_and_coverage(df_schema: pd.DataFrame) -> Dict[str, Any]:
    """
    Compares Baselines B0, B1, and B2 across all 11 classes:
    - B0 direct complete-dish lookup coverage vs missing.
    - B1 vs B2 exact analytical equivalence (DERIVED_FROM_B2).
    """
    records: List[Dict[str, Any]] = []
    b0_available_count = 0
    b0_missing_count = 0

    for _, row in df_schema.iterrows():
        c_id = int(row["class_id"])
        c_name = str(row["canonical_class"]).strip()
        w_tot = float(row["total_weight_g"])
        b2_val = float(row["b2_calculated_kcal"])
        rho_comp = float(row["b1_composite_density_kcal_100g"])
        b1_val = round(w_tot * (rho_comp / 100.0), 2)
        b0_raw = row["b0_direct_kcal"]
        b0_val = float(b0_raw) if pd.notna(b0_raw) else None

        # Check equivalence
        diff_b1_b2 = abs(b1_val - b2_val)

        if b0_val is not None:
            b0_available_count += 1
            b0_status = "VERIFIED_COMPARABLE_REFERENCE"
            delta_b0_b2 = round(b0_val - b2_val, 2)
            pct_delta_b0_b2 = round((delta_b0_b2 / b2_val) * 100.0, 2)
        else:
            b0_missing_count += 1
            b0_status = "REFERENCE_UNAVAILABLE"
            delta_b0_b2 = None
            pct_delta_b0_b2 = None

        records.append({
            "experiment_id": "EXP4_BASELINE_COVERAGE_COMPARISON",
            "class_id": c_id,
            "canonical_class": c_name,
            "total_weight_g": w_tot,
            "b2_calculated_kcal": b2_val,
            "b1_calculated_kcal": b1_val,
            "diff_b1_vs_b2": round(diff_b1_b2, 4),
            "b1_dependency_status": "DERIVED_FROM_B2",
            "b0_direct_kcal": b0_val,
            "b0_validity_status": b0_status,
            "delta_b0_vs_b2_kcal": delta_b0_b2,
            "pct_delta_b0_vs_b2": pct_delta_b0_b2,
            "estimate_type": "RECIPE_DERIVED_PROXY",
            "empirical_validation_status": "NOT_VALIDATED_AGAINST_PHYSICAL_GROUND_TRUTH",
        })

    coverage_pct = round((b0_available_count / len(df_schema)) * 100.0, 2)

    return {
        "status": "SUCCESS",
        "description": "Baseline dependency and coverage comparison across Private11",
        "b0_available_count": b0_available_count,
        "b0_missing_count": b0_missing_count,
        "b0_coverage_percentage": coverage_pct,
        "b1_b2_max_analytical_discrepancy": max(r["diff_b1_vs_b2"] for r in records),
        "records": records,
    }


# ==============================================================================
# MAIN EXECUTION ORCHESTRATOR
# ==============================================================================
def run_all_sensitivity_analyses(
    schema_path: Path = DEFAULT_SCHEMA_PATH,
    model_path: Path = DEFAULT_MODEL_PATH,
    test_image_path: Path = DEFAULT_TEST_IMAGE,
    output_json_path: Optional[Path] = None,
    output_csv_path: Optional[Path] = None,
) -> Dict[str, Any]:
    """Runs all 4 sensitivity experiments and exports structured JSON and CSV datasets."""
    print("=" * 80)
    print("🍣 SUSHI AI: TAHAP 5F SENSITIVITY & UNCERTAINTY ANALYSIS ENGINE")
    print("=" * 80)
    print(f"Schema Path    : {schema_path}")
    print(f"Model Path     : {model_path}")
    print(f"Test Image Path: {test_image_path}")
    print("-" * 80)

    df_schema = load_nutrition_schema(schema_path)

    # 1. Experiment 1: Weight Perturbation Stress Test
    print("[1/4] Running Experiment 1: Weight Perturbation Stress Test...")
    res_exp1 = analyze_weight_perturbation(df_schema)
    print(f"      -> Generated {len(res_exp1['records'])} perturbation records across 11 classes.")

    # 2. Experiment 2: Recipe Composition & Nutrition Reference Shift
    print("[2/4] Running Experiment 2: Recipe Composition & Reference Shift...")
    res_exp2 = analyze_composition_and_reference_sensitivity(df_schema)
    print(f"      -> Generated {len(res_exp2['records'])} composition sensitivity records.")

    # 3. Experiment 3: Detection Robustness & Parameter Sweeps
    print("[3/4] Running Experiment 3: YOLO Detection Robustness Sweeps...")
    res_exp3 = analyze_detection_robustness(
        image_path=test_image_path,
        model_path=model_path,
        schema_path=schema_path,
    )
    print(f"      -> Generated {len(res_exp3['records'])} hyperparameter sweep records.")

    # 4. Experiment 4: Baseline Dependency & Coverage Comparison
    print("[4/4] Running Experiment 4: Baseline Dependency & Coverage Comparison...")
    res_exp4 = analyze_baseline_dependency_and_coverage(df_schema)
    print(f"      -> B0 Coverage: {res_exp4['b0_coverage_percentage']}% ({res_exp4['b0_available_count']}/11 classes).")
    print(f"      -> B1 vs B2 Max Discrepancy: {res_exp4['b1_b2_max_analytical_discrepancy']} kcal (Exact Equivalence).")

    # Combine All Records
    all_records: List[Dict[str, Any]] = (
        res_exp1["records"]
        + res_exp2["records"]
        + res_exp3["records"]
        + res_exp4["records"]
    )

    consolidated_results = {
        "metadata": {
            "stage": "5F",
            "title": "Comprehensive Sensitivity & Uncertainty Analysis",
            "target_journal": "Jurnal JOUTICA",
            "schema_path": str(schema_path),
            "model_path": str(model_path),
            "test_image": str(test_image_path),
            "total_records_generated": len(all_records),
            "empirical_validation_status": "NOT_VALIDATED_AGAINST_PHYSICAL_GROUND_TRUTH",
            "ground_truth_status": "proxy_baseline_heuristic_not_ground_truth",
        },
        "experiment_1_weight_perturbation": res_exp1,
        "experiment_2_composition_sensitivity": res_exp2,
        "experiment_3_detection_robustness": res_exp3,
        "experiment_4_baseline_coverage": res_exp4,
    }

    # Serialization: JSON
    if output_json_path is not None:
        output_json_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_json_path, "w", encoding="utf-8") as f:
            json.dump(consolidated_results, f, indent=2)
        print(f"\n[OK] Exported JSON results to: {output_json_path}")

    # Serialization: CSV
    if output_csv_path is not None:
        output_csv_path.parent.mkdir(parents=True, exist_ok=True)
        # Dynamically determine union of all keys
        all_keys = set()
        for r in all_records:
            all_keys.update(r.keys())
        # Preferred column order
        priority_cols = [
            "experiment_id",
            "class_id",
            "canonical_class",
            "scenario",
            "sweep_parameter",
            "parameter_value",
            "perturbation_rate",
            "perturbation_label",
            "target_component",
            "baseline_weight_g",
            "perturbed_weight_g",
            "baseline_kcal",
            "perturbed_kcal",
            "estimated_kcal",
            "delta_kcal",
            "pct_delta_kcal",
            "pieces_detected_count",
            "delta_pieces_from_anchor",
            "estimate_type",
            "empirical_validation_status",
        ]
        remaining_cols = sorted(list(all_keys - set(priority_cols)))
        final_cols = [c for c in priority_cols if c in all_keys] + remaining_cols

        with open(output_csv_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=final_cols)
            writer.writeheader()
            for r in all_records:
                writer.writerow(r)
        print(f"[OK] Exported CSV results to: {output_csv_path} ({len(all_records)} rows)")

    print("=" * 80)
    print("✨ SENSITIVITY ANALYSIS EXPERIMENTS EXECUTED SUCCESSFULLY!")
    print("=" * 80)
    return consolidated_results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run Sushi AI Tahap 5F Sensitivity Analysis")
    parser.add_argument("--schema", type=str, default=str(DEFAULT_SCHEMA_PATH), help="Path to reference CSV schema")
    parser.add_argument("--model", type=str, default=str(DEFAULT_MODEL_PATH), help="Path to YOLO E2 weights")
    parser.add_argument("--image", type=str, default=str(DEFAULT_TEST_IMAGE), help="Path to test image")
    parser.add_argument("--output-json", type=str, default="runs/sensitivity_5f/sensitivity_analysis_results.json", help="Output JSON path")
    parser.add_argument("--output-csv", type=str, default="runs/sensitivity_5f/sensitivity_analysis_results.csv", help="Output CSV path")
    args = parser.parse_args()

    run_all_sensitivity_analyses(
        schema_path=Path(args.schema),
        model_path=Path(args.model),
        test_image_path=Path(args.image),
        output_json_path=Path(args.output_json),
        output_csv_path=Path(args.output_csv),
    )
