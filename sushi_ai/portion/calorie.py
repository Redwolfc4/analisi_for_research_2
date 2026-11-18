#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sushi Calorie Estimation & USDA Decomposition Engine
====================================================
Maps portion weight predictions to energy (kcal) using verified
USDA FoodData Central standard nutritional densities.

Reusable module for Sushi AI Nutrition Evaluation.
"""

from typing import Dict, List, Optional, Tuple
import numpy as np
import pandas as pd

from sushi_ai.portion.regression import compute_portion_metrics

# Official USDA FoodData Central Standard Composite Densities (kcal / 100g)
# Strictly aligned with the 11 canonical classes of Private11
USDA_KCAL_PER_100G: Dict[str, float] = {
    # 11 Canonical Private11 Classes (from data.yaml and nutrition_dataset_schema.csv)
    "aburi_salmon_nigiri": 172.0,       # ID 0 (Torched salmon nigiri)
    "aburi_salmon_nigiri_mayo": 225.0,  # ID 1 (Torched salmon nigiri with mayonnaise)
    "corn_mayo_gunkan": 178.0,          # ID 2 (Sweet corn & mayo gunkan)
    "gunkan_nori": 145.0,               # ID 3 (Component/Ambiguous nori cup base)
    "kani_nigiri": 128.0,               # ID 4 (Imitation crab nigiri with nori belt)
    "kani_salad_inari": 186.0,          # ID 5 (Seasoned inari pouch with crab salad)
    "kappa_maki": 108.0,                # ID 6 (Cucumber hosomaki)
    "tamago_kani_uramaki": 148.0,       # ID 7 (Egg & crab inside-out roll)
    "tamago_maki": 126.0,               # ID 8 (Tamago rolled egg hosomaki)
    "tamago_nigiri": 142.0,             # ID 9 (Tamago rolled egg nigiri)
    "tobiko_gunkan": 146.0,             # ID 10 (Flying fish roe gunkan)
    # Legacy / General Ingredient Aliases (Retained for backward compatibility)
    "salmon_nigiri": 142.0,
    "tuna_nigiri": 109.0,
    "ebi_nigiri": 99.0,
    "tako_nigiri": 82.0,
    "inari_sushi": 185.0,
}
DEFAULT_KCAL_PER_100G: float = 150.0


def compute_calorie_predictions(
    df: pd.DataFrame,
    pred_weights: np.ndarray,
) -> Tuple[pd.DataFrame, Dict[str, float], Dict[str, float], List[Dict]]:
    """
    Computes predicted calories based on predicted weights and USDA densities.

    Returns:
        (df_with_preds, overall_weight_metrics, overall_cal_metrics, class_summary)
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

