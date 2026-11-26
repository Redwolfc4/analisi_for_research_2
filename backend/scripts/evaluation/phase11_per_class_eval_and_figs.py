#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Task 1.1.5 & 1.1.6: Class Support Alignment & Comprehensive Per-Class Evaluation
================================================================================
Generates evaluation_class_support.csv, per_class_metrics_complete.csv,
calorie_relevant_detection_errors.csv, and publication-grade matplotlib figures
from actual evaluation_summary.json and sushi_v7_remediated ground-truth labels.
"""

import csv
import json
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[3]
V7_DIR = PROJECT_ROOT / "backend" / "data" / "sushi_v7_remediated"
EVAL_JSON = PROJECT_ROOT / "backend" / "runs" / "sushi" / "evaluation_report_phase01" / "evaluation_summary.json"
SCHEMA_CSV = PROJECT_ROOT / "backend" / "data" / "schemas" / "usda_verified_nutrition_reference_v4.csv"
OUT_DIR = PROJECT_ROOT / "docs" / "07_final_scientific_closure" / "phase_01_1_scientific_gap_closure"
TABLES_DIR = OUT_DIR / "tables"
FIGS_DIR = OUT_DIR / "evaluation_figures"


def count_support(split_dir: Path, num_classes: int) -> tuple[Counter, Counter]:
    img_cnt = Counter()
    obj_cnt = Counter()
    for lp in (split_dir / "labels").glob("*.txt"):
        present = set()
        for ln in lp.read_text(encoding="utf-8").splitlines():
            if ln.strip():
                cid = int(ln.split()[0])
                obj_cnt[cid] += 1
                present.add(cid)
        for cid in present:
            img_cnt[cid] += 1
    return img_cnt, obj_cnt


def main() -> None:
    TABLES_DIR.mkdir(parents=True, exist_ok=True)
    FIGS_DIR.mkdir(parents=True, exist_ok=True)

    cfg = yaml.safe_load((V7_DIR / "data.yaml").read_text(encoding="utf-8"))
    names = {int(k): str(v) for k, v in cfg["names"].items()}
    eval_data = json.loads(EVAL_JSON.read_text(encoding="utf-8"))

    val_img, val_obj = count_support(V7_DIR / "valid", len(names))
    tst_img, tst_obj = count_support(V7_DIR / "test_internal", len(names))

    # 1. evaluation_class_support.csv
    support_rows = []
    for cid, cname in sorted(names.items()):
        e9d_test = eval_data["test_internal_v7_metrics"]["E9_D_synthetic_expansion"]["per_class"].get(cname)
        e9d_val = eval_data["valid_metrics"]["E9_D_synthetic_expansion"]["per_class"].get(cname)
        support_rows.append({
            "class_id": cid,
            "class_name": cname,
            "valid_images": val_img[cid],
            "valid_instances": val_obj[cid],
            "valid_e9d_ap50": round(e9d_val["ap50"] * 100, 2) if e9d_val else None,
            "test_internal_images": tst_img[cid],
            "test_internal_instances": tst_obj[cid],
            "test_internal_e9d_ap50": round(e9d_test["ap50"] * 100, 2) if (e9d_test and tst_obj[cid] > 0) else None,
            "test_internal_status": "EVALUATED" if tst_obj[cid] > 0 else "NOT_EVALUABLE_NO_GROUND_TRUTH",
        })
    with open(TABLES_DIR / "evaluation_class_support.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(support_rows[0].keys()))
        w.writeheader()
        w.writerows(support_rows)

    # 2. per_class_metrics_complete.csv across all 5 models on test_internal
    complete_rows = []
    models = ["E8_baseline", "E9_control", "E9_C_augmentation", "E9_D_synthetic_expansion", "E9_E_class_balanced"]
    for mname in models:
        pc_map = eval_data["test_internal_v7_metrics"][mname]["per_class"]
        for cid, cname in sorted(names.items()):
            sup_img = tst_img[cid]
            sup_obj = tst_obj[cid]
            m = pc_map.get(cname)
            if sup_obj == 0 or m is None:
                complete_rows.append({
                    "model_id": mname,
                    "split": "test_internal",
                    "class_id": cid,
                    "class_name": cname,
                    "image_support": sup_img,
                    "instance_support": sup_obj,
                    "precision": None,
                    "recall": None,
                    "f1_score": None,
                    "ap50": None,
                    "ap50_95": None,
                    "evaluation_status": "NOT_EVALUABLE_NO_GROUND_TRUTH",
                })
            else:
                complete_rows.append({
                    "model_id": mname,
                    "split": "test_internal",
                    "class_id": cid,
                    "class_name": cname,
                    "image_support": sup_img,
                    "instance_support": sup_obj,
                    "precision": round(m["precision"] * 100, 2),
                    "recall": round(m["recall"] * 100, 2),
                    "f1_score": round(m["f1"] * 100, 2),
                    "ap50": round(m["ap50"] * 100, 2),
                    "ap50_95": round(m["ap50_95"] * 100, 2),
                    "evaluation_status": "EVALUATED",
                })
    with open(TABLES_DIR / "per_class_metrics_complete.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(complete_rows[0].keys()))
        w.writeheader()
        w.writerows(complete_rows)

    # 3. calorie_relevant_detection_errors.csv
    schema_df = pd.read_csv(SCHEMA_CSV)
    kcal_map = dict(zip(schema_df["canonical_class"].astype(str).str.strip(), schema_df["b2_calculated_kcal"]))
    focus_classes = ["aburi_salmon_nigiri", "aburi_salmon_nigiri_mayo", "plain_inari", "gunkan_nori", "tobiko_gunkan"]
    cal_rows = []
    for cname in focus_classes:
        e8_m = eval_data["test_internal_v7_metrics"]["E8_baseline"]["per_class"].get(cname)
        e9d_m = eval_data["test_internal_v7_metrics"]["E9_D_synthetic_expansion"]["per_class"].get(cname)
        cal_rows.append({
            "class_name": cname,
            "reference_b2_kcal_per_piece": kcal_map.get(cname, "N/A"),
            "e8_test_ap50": round(e8_m["ap50"] * 100, 2) if e8_m else "N/A",
            "e9d_test_ap50": round(e9d_m["ap50"] * 100, 2) if e9d_m else "N/A",
            "sensitivity_note": "Reference-based caloric impact only (not empirical weight validation)",
        })
    with open(TABLES_DIR / "calorie_relevant_detection_errors.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(cal_rows[0].keys()))
        w.writeheader()
        w.writerows(cal_rows)

    # 4. Generate 4 Evaluation Figures
    df_e9d = pd.DataFrame([r for r in complete_rows if r["model_id"] == "E9_D_synthetic_expansion" and r["ap50"] is not None])
    df_e9d = df_e9d.sort_values("ap50", ascending=True)

    plt.figure(figsize=(10, 7))
    plt.barh(df_e9d["class_name"], df_e9d["ap50"], color="#FF654F")
    plt.xlabel("AP@50 (%)")
    plt.title("E9-D Per-Class AP@50 on Remediated test_internal (20 Evaluated Classes)")
    plt.xlim(0, 105)
    plt.tight_layout()
    plt.savefig(FIGS_DIR / "per_class_ap50_e9d.png", dpi=150)
    plt.close()

    df_e9d_95 = df_e9d.sort_values("ap50_95", ascending=True)
    plt.figure(figsize=(10, 7))
    plt.barh(df_e9d_95["class_name"], df_e9d_95["ap50_95"], color="#0F1C2B")
    plt.xlabel("AP@50-95 (%)")
    plt.title("E9-D Per-Class AP@50-95 on Remediated test_internal (20 Evaluated Classes)")
    plt.xlim(0, 100)
    plt.tight_layout()
    plt.savefig(FIGS_DIR / "per_class_ap50_95_e9d.png", dpi=150)
    plt.close()

    df_sup = pd.DataFrame(support_rows).sort_values("test_internal_instances", ascending=True)
    plt.figure(figsize=(10, 7))
    plt.barh(df_sup["class_name"], df_sup["test_internal_instances"], color="#3B82F6")
    plt.xlabel("Ground-Truth Instance Support (test_internal)")
    plt.title("Remediated test_internal Class Support Distribution (gunkan_nori = 0)")
    plt.tight_layout()
    plt.savefig(FIGS_DIR / "class_support_distribution.png", dpi=150)
    plt.close()

    # E8 vs E9-D delta chart
    e8_rows = {r["class_name"]: r["ap50"] for r in complete_rows if r["model_id"] == "E8_baseline" and r["ap50"] is not None}
    deltas = []
    for _, r in df_e9d.iterrows():
        c = r["class_name"]
        if c in e8_rows:
            deltas.append((c, r["ap50"] - e8_rows[c]))
    deltas.sort(key=lambda x: x[1])
    plt.figure(figsize=(10, 7))
    colors = ["#DC2626" if d < 0 else "#16A34A" for _, d in deltas]
    plt.barh([c for c, _ in deltas], [d for _, d in deltas], color=colors)
    plt.axvline(0, color="#64748B", linewidth=1)
    plt.xlabel("AP@50 Delta (E9-D minus E8, percentage points)")
    plt.title("E8 vs. E9-D Per-Class AP@50 Comparison on Remediated test_internal")
    plt.tight_layout()
    plt.savefig(FIGS_DIR / "e8_vs_e9d_class_regression.png", dpi=150)
    plt.close()

    print("Generated all Task 1.1.5 & 1.1.6 tables and figures successfully!")


if __name__ == "__main__":
    main()

