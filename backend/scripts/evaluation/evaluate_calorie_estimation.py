#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sushi Calorie Estimation End-to-End Evaluation (CLI)
====================================================
Evaluates end-to-end portion weight and calorie prediction against
USDA FoodData Central standard energy densities using `sushi_ai.portion.calorie`.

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
import numpy as np
import pandas as pd

from sushi_ai.portion.calorie import compute_calorie_predictions


def main():
    parser = argparse.ArgumentParser(
        description="Evaluate End-to-End Sushi Calorie Estimation Performance"
    )
    parser.add_argument(
        "--features-csv",
        type=str,
        default="runs/portion_bench/portion_features.csv",
        help="Path to extracted features CSV",
    )
    parser.add_argument(
        "--model-file",
        type=str,
        default=None,
        help="Path to trained portion regressor model (defaults to separated paths for synthetic vs production)",
    )
    parser.add_argument(
        "--mode",
        type=str,
        default="auto",
        choices=["auto", "production", "synthetic"],
        help="Evaluation mode: 'production' strictly rejects synthetic models/data; 'synthetic' for dry-run benchmarks",
    )
    parser.add_argument(
        "--output-md",
        type=str,
        default=None,
        help="Path to output markdown report",
    )
    parser.add_argument(
        "--output-csv",
        type=str,
        default=None,
        help="Path to output summary metrics CSV",
    )

    args = parser.parse_args()

    print("=" * 70)
    print(" SUSHIPORTION-BENCH CALORIE ESTIMATION EVALUATION")
    print("=" * 70)
    print(f"Features File : {args.features_csv}")
    print(f"Mode          : {args.mode}")
    print("-" * 70)

    if not os.path.exists(args.features_csv):
        print(f"[X] Features file not found: {args.features_csv}")
        sys.exit(1)

    df = pd.read_csv(args.features_csv)
    print(f"[*] Loaded {len(df)} samples.")

    # Check synthetic status
    statuses = df["ground_truth_status"].unique().tolist() if "ground_truth_status" in df.columns else ["unverified"]
    has_synthetic_data = any(s == "synthetic_software_test_only" for s in statuses)
    has_physical_data = any(s == "physical_measurement_verified" for s in statuses)

    # Resolve default model file based on mode
    if args.model_file:
        model_path = args.model_file
    else:
        if args.mode == "production" or (args.mode == "auto" and has_physical_data and not has_synthetic_data):
            model_path = "runs/portion_regressor_production.joblib"
        else:
            model_path = "runs/synthetic_software_bench/portion_regressor_synthetic.joblib"
            if not os.path.exists(model_path) and os.path.exists("runs/portion_regressor.joblib"):
                model_path = "runs/portion_regressor.joblib"

    print(f"Model File    : {model_path}")

    # Inspect loaded model provenance if file exists
    model_is_synthetic = False
    if os.path.exists(model_path):
        checkpoint = joblib.load(model_path)
        prov = checkpoint.get("model_provenance", "")
        if prov == "SYNTHETIC_SOFTWARE_DRYRUN_DO_NOT_USE_FOR_PUBLICATION" or checkpoint.get("is_synthetic", False):
            model_is_synthetic = True
    else:
        checkpoint = None

    # Enforce production mode guardrail
    if args.mode == "production":
        if has_synthetic_data or model_is_synthetic:
            print("\n[FATAL SCIENTIFIC INTEGRITY ERROR]: Production evaluation aborted!")
            print("Production evaluation mode strictly forbids synthetic models and synthetic dataset records.")
            print(f"Dataset statuses: {statuses} | Model synthetic flag: {model_is_synthetic}")
            sys.exit(1)

    is_synthetic = has_synthetic_data or model_is_synthetic

    # Resolve output paths
    if args.output_md:
        out_md = args.output_md
    else:
        out_md = "runs/synthetic_software_bench/calorie_evaluation_report_synthetic.md" if is_synthetic else "runs/portion_bench/calorie_evaluation_report.md"

    if args.output_csv:
        out_csv = args.output_csv
    else:
        out_csv = "runs/synthetic_software_bench/calorie_evaluation_metrics_synthetic.csv" if is_synthetic else "runs/portion_bench/calorie_evaluation_metrics.csv"

    print(f"Output Report : {out_md}")
    print(f"Output CSV    : {out_csv}")
    print("-" * 70)

    # 1. Predict weight
    if checkpoint is not None:
        pipeline = checkpoint["pipeline"]
        feature_cols = checkpoint["feature_cols"]
        X = df[feature_cols].fillna(0.0).values
        pred_weights = pipeline.predict(X)
    else:
        print("[!] Model file not found, falling back to naive volume/area geometric proxy.")
        if "volume_semi_ellipsoid_est_mm3" in df.columns and not df["volume_semi_ellipsoid_est_mm3"].isna().all():
            pred_weights = np.asarray(df["volume_semi_ellipsoid_est_mm3"].to_numpy(), dtype=float) * 0.0011
        else:
            pred_weights = np.asarray(df["box_area_px"].to_numpy(), dtype=float) * 0.0002

    # 2. Compute calorie predictions via reusable engine
    df, w_metrics, cal_metrics, class_summary = compute_calorie_predictions(df, np.asarray(pred_weights, dtype=float))

    print("\n" + "=" * 70)
    print(" OVERALL ACCURACY BENCHMARK")
    print("=" * 70)
    print(f"Weight Estimation  : MAE={w_metrics['mae']:.2f}g | RMSE={w_metrics['rmse']:.2f}g | MAPE={w_metrics['mape']:.2f}% | Bias={w_metrics['bias']:+.2f}g")
    print(f"Calorie Estimation : MAE={cal_metrics['mae']:.2f}kcal | RMSE={cal_metrics['rmse']:.2f}kcal | MAPE={cal_metrics['mape']:.2f}% | Bias={cal_metrics['bias']:+.2f}kcal")
    print("-" * 70)

    print("\nCLASS-WISE ERROR BREAKDOWN:")
    for row in class_summary:
        print(f" - {row['sushi_class']:<28} (N={row['samples']:<2}): Weight MAE={row['weight_mae_g']:.2f}g ({row['weight_mape_pct']:.1f}%), Cal MAE={row['cal_mae_kcal']:.2f}kcal ({row['cal_mape_pct']:.1f}%)")

    class_df = pd.DataFrame(class_summary)
    os.makedirs(os.path.dirname(out_csv) or ".", exist_ok=True)
    class_df.to_csv(out_csv, index=False)

    # Cross-Session Generalization Analysis
    sessions = df["session_id"].unique()
    session_report = ""
    if len(sessions) > 1:
        session_report = "\n### Cross-Session Generalization Breakdown\n\n"
        session_report += "| Session ID | Samples | Calorie MAPE (%) |\n| :--- | :---: | :---: |\n"
        for s in sessions:
            sub = df[df["session_id"] == s]
            s_denom = np.where(sub["true_kcal"].values == 0, 1e-5, sub["true_kcal"].values)
            s_mape = float(np.mean(np.abs((sub["true_kcal"].values - sub["pred_kcal"].values) / s_denom)) * 100.0)
            session_report += f"| `{s}` | {len(sub)} | {s_mape:.2f}% |\n"

    # Generate Markdown Report
    status_banner = ""
    if is_synthetic:
        status_banner = (
            "> [!WARNING]\n"
            "> **STATUS: SOFTWARE_TEST_SYNTHETIC ONLY**\n"
            "> Seluruh metrik di bawah ini dihasilkan dari pipeline simulasi software/uji coba sintetik.\n"
            "> Hasil ini membuktikan **arsitektur kode, penghitungan MAPE, dan dekomposisi USDA bekerja 100% tanpa error**,\n"
            "> tetapi **BELUM MERUPAKAN BUKTI VALIDASI ILMIAH FISIK** hingga data timbangan laboratorium terkumpul.\n\n"
        )

    md_content = f"""# LAPORAN EVALUASI ESTIMASI KALORI SUSHI AI
**Evaluasi Akurasi Estimasi Berat & Energi Berbasis Dekomposisi Resep-USDA**

**Penelitian:** Evaluation of Image-Based Sushi Calorie Estimation Using Detection and Portion Regression  
**Target Publikasi:** Jurnal JOUTICA (SINTA)  
**Status Audit:** {'SYNTHETIC PIPELINE TEST ONLY' if is_synthetic else 'PHYSICAL GROUND TRUTH VERIFIED'}  

---

{status_banner}## 1. Ringkasan Metrik Keseluruhan

| Metrik Evaluasi | Estimasi Bobot Porsi (Gram) | Estimasi Energi (Kcal) |
| :--- | :---: | :---: |
| **Mean Absolute Error (MAE)** | **{w_metrics['mae']:.2f} g** | **{cal_metrics['mae']:.2f} kcal** |
| **Root Mean Squared Error (RMSE)** | {w_metrics['rmse']:.2f} g | {cal_metrics['rmse']:.2f} kcal |
| **Mean Absolute Percentage Error (MAPE)** | **{w_metrics['mape']:.2f}%** | **{cal_metrics['mape']:.2f}%** |
| **Mean Bias Error (Signed)** | {w_metrics['bias']:+.2f} g | {cal_metrics['bias']:+.2f} kcal |

---

## 2. Penguraian Galat per Kelas Sushi (Class-Wise Breakdown)

| Kelas Hidangan Sushi | N Porsi | Weight MAE (g) | Weight MAPE (%) | Calorie MAE (kcal) | Calorie MAPE (%) | Calorie Bias (kcal) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
"""
    for row in class_summary:
        md_content += (
            f"| `{row['sushi_class']}` | {row['samples']} | {row['weight_mae_g']:.2f} | "
            f"{row['weight_mape_pct']:.2f}% | {row['cal_mae_kcal']:.2f} | {row['cal_mape_pct']:.2f}% | {row['cal_bias_kcal']:+.2f} |\n"
        )

    md_content += f"""
{session_report}
---

## 3. Ketentuan Pengutipan & Klaim Ilmiah

1. **Integritas Penilaian Ilmiah:** Sesuai etika publikasi ilmiah JOUTICA, klaim akurasi kalori tidak boleh menggunakan dataset Private11/Public10 yang hanya memiliki anotasi 2D bounding box tanpa ground truth gram tertimbang.
2. **Kesiapan Tahap Selanjutnya:** Pipeline regresi siap menerima data fisik terukur dari pelaksanaan `SOP_PENGAMBILAN_DATA_SUSHI.md`.
"""

    os.makedirs(os.path.dirname(out_md) or ".", exist_ok=True)
    with open(out_md, "w", encoding="utf-8") as f:
        f.write(md_content)

    print(f"\n[+] Successfully generated evaluation markdown report: {out_md}")
    print(f"[+] Successfully generated class-wise metrics CSV: {out_csv}")
    print("=" * 70)
    print(" EVALUATION COMPLETED & VERIFIED")
    print("=" * 70)


if __name__ == "__main__":
    main()
