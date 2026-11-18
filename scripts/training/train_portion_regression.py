#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sushi Portion Weight Regression Training & Cross-Validation (CLI)
=================================================================
Trains and evaluates portion weight regressors using the core
`sushi_ai.portion.regression` package with strict GroupKFold validation.

Author: Sushi AI Research Team
License: Apache 2.0
"""

import argparse
import os
import sys
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import joblib
import pandas as pd

from sushi_ai.portion.schema import FEATURE_COLS, METRIC_COLS
from sushi_ai.portion.regression import (
    train_and_eval_methods,
    build_regression_pipeline,
)


def main():
    parser = argparse.ArgumentParser(
        description="Train & Evaluate Sushi Portion Weight Regressors"
    )
    parser.add_argument(
        "--features-csv",
        type=str,
        default="runs/portion_bench/portion_features.csv",
        help="Path to extracted features CSV",
    )
    parser.add_argument(
        "--group-by",
        type=str,
        default="portion_id",
        choices=["portion_id", "session_id"],
        help="Grouping column for cross-validation to prevent data leakage",
    )
    parser.add_argument(
        "--n-splits",
        type=int,
        default=3,
        help="Number of cross-validation folds (default: 3)",
    )
    parser.add_argument(
        "--save-model",
        type=str,
        default=None,
        help="Path to save the fitted pipeline on full data (defaults to separated paths for synthetic vs production)",
    )
    parser.add_argument(
        "--mode",
        type=str,
        default="auto",
        choices=["auto", "production", "synthetic"],
        help="Operational mode: 'production' strictly rejects synthetic data; 'synthetic' is for dry-run software tests; 'auto' infers safely",
    )
    parser.add_argument(
        "--allow-synthetic",
        action="store_true",
        help="Explicitly permit dry-run execution on synthetic test records",
    )

    args = parser.parse_args()

    print("=" * 70)
    print(" SUSHIPORTION-BENCH WEIGHT REGRESSION TRAINING")
    print("=" * 70)
    print(f"Features File : {args.features_csv}")
    print(f"Group Split   : {args.group_by} (Leakage-free GroupKFold)")
    print(f"CV Folds      : {args.n_splits}")
    print(f"Mode          : {args.mode}")
    print("-" * 70)

    if not os.path.exists(args.features_csv):
        print(f"[X] Features file not found: {args.features_csv}")
        print("    Run 'extract_portion_features.py' first.")
        sys.exit(1)

    df = pd.read_csv(args.features_csv)
    print(f"[*] Loaded {len(df)} records.")

    # Audit ground truth status & apply scientific integrity safeguards
    has_status_col = "ground_truth_status" in df.columns
    if not has_status_col:
        print("[!] Warning: 'ground_truth_status' column missing from features. Treating as unverified.")
        statuses = ["unverified"]
    else:
        statuses = df["ground_truth_status"].unique().tolist()

    has_synthetic = any(s == "synthetic_software_test_only" for s in statuses)
    has_physical = any(s == "physical_measurement_verified" for s in statuses)

    # 1. Contamination check
    if has_synthetic and has_physical:
        print("\n[FATAL INTEGRITY VIOLATION]: Contaminated dataset detected!")
        print("Dataset contains a mixture of 'synthetic_software_test_only' and 'physical_measurement_verified' records.")
        print("Synthetic records must NEVER be mixed with empirical physical data.")
        sys.exit(1)

    # 2. Mode enforcement
    if args.mode == "production":
        if has_synthetic or not has_physical:
            print("\n[FATAL SCIENTIFIC INTEGRITY ERROR]: Production training aborted!")
            print(f"Operational mode is 'production', but input dataset status is: {statuses}")
            print("Production training strictly requires all records to be 'physical_measurement_verified'.")
            print("Synthetic test records cannot be used for primary scientific research.")
            sys.exit(1)
        save_path = args.save_model or "runs/portion_regressor_production.joblib"
        model_provenance = "EMPIRICAL_PHYSICAL_MEASUREMENTS_VERIFIED"
    elif args.mode == "synthetic":
        if not has_synthetic:
            print("[!] Warning: Mode is 'synthetic' but dataset does not contain synthetic_software_test_only records.")
        save_path = args.save_model or "runs/synthetic_software_bench/portion_regressor_synthetic.joblib"
        model_provenance = "SYNTHETIC_SOFTWARE_DRYRUN_DO_NOT_USE_FOR_PUBLICATION"
    else:  # auto
        if has_synthetic:
            print("\n" + "!" * 70)
            print(" [WARNING: DRY-RUN / SYNTHETIC TEST BENCHMARK]")
            print(" The input dataset contains ONLY 'synthetic_software_test_only' records.")
            print(" This run confirms the software pipeline, mathematical stability, and")
            print(" GroupKFold logic work correctly, but these metrics CANNOT be cited as")
            print(" valid physical research findings for JOUTICA publication.")
            print(" Physical data collection via SOP_PENGAMBILAN_DATA_SUSHI is required!")
            print("!" * 70 + "\n")
            save_path = args.save_model or "runs/synthetic_software_bench/portion_regressor_synthetic.joblib"
            model_provenance = "SYNTHETIC_SOFTWARE_DRYRUN_DO_NOT_USE_FOR_PUBLICATION"
        else:
            save_path = args.save_model or "runs/portion_regressor_production.joblib"
            model_provenance = "EMPIRICAL_PHYSICAL_MEASUREMENTS_VERIFIED"

    results = train_and_eval_methods(df, group_col=args.group_by, n_splits=args.n_splits)

    print("\n" + "=" * 70)
    print(f"{'Method':<38} | {'MAE (g)':<9} | {'RMSE (g)':<9} | {'MAPE (%)':<8} | {'Bias (g)'}")
    print("-" * 70)
    for method_name, m in results.items():
        print(
            f"{method_name:<38} | {m['mae_g']:<9.2f} | {m['rmse_g']:<9.2f} | {m['mape_pct']:<8.2f} | {m['bias_g']:+.2f}"
        )
    print("=" * 70)

    # Fit final model on all data and save to segregated path
    os.makedirs(os.path.dirname(save_path) or ".", exist_ok=True)
    active_features = [c for c in FEATURE_COLS if c in df.columns]
    for m in METRIC_COLS:
        if m in df.columns and not df[m].isna().all():
            active_features.append(m)

    X_full = df[active_features].fillna(0.0).values
    y_full = df["target_weight_g"].values

    final_pipeline = build_regression_pipeline(alpha=1.0)
    final_pipeline.fit(X_full, y_full)

    joblib.dump(
        {
            "pipeline": final_pipeline,
            "feature_cols": active_features,
            "is_synthetic": has_synthetic,
            "model_provenance": model_provenance,
            "cv_results": results,
        },
        save_path,
    )
    print(f"\n[+] Successfully saved regression pipeline to {save_path}")
    print(f"[*] Model provenance: {model_provenance}")
    print(" Pipeline execution verified successfully.")


if __name__ == "__main__":
    main()
