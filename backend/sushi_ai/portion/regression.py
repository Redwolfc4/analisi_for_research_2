#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sushi Portion Weight Regression & Cross-Validation
==================================================
Implements portion weight estimation methods (Naive Baseline,
Geometric Volume Model, and Scikit-Learn ML Ridge Regressors)
using strict Group-Aware Cross Validation (GroupKFold).

Reusable module for Sushi AI Portion Estimation.
"""

from typing import Dict, List, Optional, Tuple
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from sushi_ai.portion.schema import FEATURE_COLS, METRIC_COLS


def compute_portion_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, float]:
    """
    Computes standard regression evaluation metrics:
    - MAE (Mean Absolute Error)
    - RMSE (Root Mean Squared Error)
    - MAPE (Mean Absolute Percentage Error, %)
    - Bias (Mean Signed Difference)
    """
    y_true = np.array(y_true, dtype=float)
    y_pred = np.array(y_pred, dtype=float)

    mae = float(mean_absolute_error(y_true, y_pred))
    rmse = float(np.sqrt(mean_squared_error(y_true, y_pred)))
    denom = np.where(y_true == 0, 1e-5, y_true)
    mape = float(np.mean(np.abs((y_true - y_pred) / denom)) * 100.0)
    bias = float(np.mean(y_pred - y_true))

    return {"mae": mae, "rmse": rmse, "mape": mape, "bias": bias}


def build_regression_pipeline(alpha: float = 1.0) -> Pipeline:
    """Builds standard preprocessing + Ridge regressor pipeline."""
    return Pipeline(
        [
            ("scaler", StandardScaler()),
            ("regressor", Ridge(alpha=alpha)),
        ]
    )


def train_and_eval_methods(
    df: pd.DataFrame,
    group_col: str = "portion_id",
    n_splits: int = 3,
) -> Dict[str, Dict]:
    """
    Runs Group-Aware Cross Validation for 3 portion estimation methods:
    1. Method 1: Naive Class-Average Baseline (Mean training weight per sushi class)
    2. Method 2: Geometric Semi-Ellipsoid Volume Model (Linear scaling on volume proxy)
    3. Method 3: Machine Learning Regressor (Ridge) on visual & geometric features
    """
    unique_groups = df[group_col].nunique()
    effective_splits = min(n_splits, unique_groups)

    if effective_splits < 2:
        effective_splits = 2

    gkf = GroupKFold(n_splits=effective_splits)
    groups = df[group_col].values

    # Active features
    active_features = [c for c in FEATURE_COLS if c in df.columns]
    for m in METRIC_COLS:
        if m in df.columns and not df[m].isna().all():
            active_features.append(m)

    X = df[active_features].fillna(0.0).values
    y = df["target_weight_g"].values
    classes = df["sushi_class"].values

    preds_m1 = np.zeros(len(df))
    preds_m2 = np.zeros(len(df))
    preds_m3 = np.zeros(len(df))

    has_vol = "volume_semi_ellipsoid_est_mm3" in df.columns and not df["volume_semi_ellipsoid_est_mm3"].isna().all()

    for train_idx, test_idx in gkf.split(X, y, groups=groups):
        X_train, X_test = X[train_idx], X[test_idx]
        y_train, y_test = y[train_idx], y[test_idx]
        cls_train, cls_test = classes[train_idx], classes[test_idx]

        # Method 1: Naive Class Average
        train_df_fold = pd.DataFrame({"class": cls_train, "y": y_train})
        class_means = train_df_fold.groupby("class")["y"].mean().to_dict()
        global_mean = float(y_train.mean())

        for i, c in enumerate(cls_test):
            preds_m1[test_idx[i]] = class_means.get(c, global_mean)

        # Method 2: Geometric Semi-Ellipsoid Model
        if has_vol:
            vol_train = df.iloc[train_idx]["volume_semi_ellipsoid_est_mm3"].fillna(0.0).values.reshape(-1, 1)
            vol_test = df.iloc[test_idx]["volume_semi_ellipsoid_est_mm3"].fillna(0.0).values.reshape(-1, 1)
            geo_model = LinearRegression()
            geo_model.fit(vol_train, y_train)
            preds_m2[test_idx] = geo_model.predict(vol_test)
        else:
            area_train = df.iloc[train_idx]["box_area_px"].values.reshape(-1, 1)
            area_test = df.iloc[test_idx]["box_area_px"].values.reshape(-1, 1)
            geo_model = LinearRegression()
            geo_model.fit(area_train, y_train)
            preds_m2[test_idx] = geo_model.predict(area_test)

        # Method 3: Machine Learning Regressor (Ridge)
        ml_model = build_regression_pipeline(alpha=1.0)
        ml_model.fit(X_train, y_train)
        preds_m3[test_idx] = ml_model.predict(X_test)

    y_arr = np.asarray(y, dtype=float)
    res_m1 = compute_portion_metrics(y_arr, preds_m1)
    res_m2 = compute_portion_metrics(y_arr, preds_m2)
    res_m3 = compute_portion_metrics(y_arr, preds_m3)

    return {
        "Method 1: Naive Class Average": {
            "mae_g": res_m1["mae"],
            "rmse_g": res_m1["rmse"],
            "mape_pct": res_m1["mape"],
            "bias_g": res_m1["bias"],
        },
        "Method 2: Geometric Ellipsoid Volume": {
            "mae_g": res_m2["mae"],
            "rmse_g": res_m2["rmse"],
            "mape_pct": res_m2["mape"],
            "bias_g": res_m2["bias"],
        },
        "Method 3: ML Visual Regressor (Ridge)": {
            "mae_g": res_m3["mae"],
            "rmse_g": res_m3["rmse"],
            "mape_pct": res_m3["mape"],
            "bias_g": res_m3["bias"],
        },
    }

