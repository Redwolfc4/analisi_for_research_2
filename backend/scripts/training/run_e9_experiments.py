#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Task 1.8, 1.9 & 1.10: Controlled E9 Training Matrix, Independent Evaluation & Ablation
====================================================================================
Trains E9 candidates from clean COCO pretrained yolov8n.pt (zero test-set lineage
contamination), selects best candidate on valid split, and evaluates all models on
frozen real test_internal split of sushi_v7_remediated.
"""

import csv
import hashlib
import json
from pathlib import Path

import pandas as pd
import yaml
from ultralytics import YOLO

PROJECT_ROOT = Path(__file__).resolve().parents[3]
BACKEND_DIR = PROJECT_ROOT / "backend"
RUNS_DIR = BACKEND_DIR / "runs" / "sushi"
EVAL_OUT_DIR = RUNS_DIR / "evaluation_report_phase01"
BASE_WEIGHTS = BACKEND_DIR / "weights" / "yolov8n.pt"
E8_WEIGHTS = RUNS_DIR / "E8_unified_21class_v7" / "weights" / "best.pt"

DOCS_DIR = PROJECT_ROOT / "docs" / "07_final_scientific_closure" / "phase_01_model_dataset_lock"
TABLES_DIR = DOCS_DIR / "tables"
MANIFESTS_DIR = DOCS_DIR / "manifests"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def make_abs_yaml(ds_dir: Path, name: str) -> Path:
    cfg = yaml.safe_load((ds_dir / "data.yaml").read_text(encoding="utf-8"))
    cfg["path"] = str(ds_dir.resolve())
    tmp = Path(f"/tmp/{name}_data.yaml")
    tmp.write_text(yaml.safe_dump(cfg, sort_keys=False), encoding="utf-8")
    return tmp


def eval_model(weights_path: Path, data_yaml: Path, split: str) -> dict:
    model = YOLO(str(weights_path))
    res = model.val(data=str(data_yaml), split=split, imgsz=640, batch=16, workers=2, verbose=False, plots=False)
    p = float(res.box.mp)
    r = float(res.box.mr)
    f1 = (2 * p * r / (p + r)) if (p + r) > 0 else 0.0
    per_cls = {}
    for i, cid in enumerate(res.box.ap_class_index):
        cname = res.names[int(cid)]
        cp = float(res.box.p[i])
        cr = float(res.box.r[i])
        cf1 = (2 * cp * cr / (cp + cr)) if (cp + cr) > 0 else 0.0
        per_cls[cname] = {
            "precision": round(cp, 5),
            "recall": round(cr, 5),
            "f1": round(cf1, 5),
            "ap50": round(float(res.box.ap50[i]), 5),
            "ap50_95": round(float(res.box.ap[i]), 5),
        }
    return {
        "precision": round(p, 5),
        "recall": round(r, 5),
        "f1": round(f1, 5),
        "map50": round(float(res.box.map50), 5),
        "map50_95": round(float(res.box.map), 5),
        "speed_inference_ms": round(float(res.speed.get("inference", 0.0)), 2),
        "per_class": per_cls,
    }


def main() -> None:
    EVAL_OUT_DIR.mkdir(parents=True, exist_ok=True)
    TABLES_DIR.mkdir(parents=True, exist_ok=True)
    MANIFESTS_DIR.mkdir(parents=True, exist_ok=True)

    experiments = [
        ("E9_control", BACKEND_DIR / "data" / "sushi_v7_remediated", "Clean remediated split (no extra aug/syn/bal)"),
        ("E9_C_augmentation", BACKEND_DIR / "data" / "sushi_v7_aug", "E9-Control + controlled minority augmentation"),
        ("E9_D_synthetic_expansion", BACKEND_DIR / "data" / "sushi_v7_syn", "E9-C + accepted synthetic pilot & train-only augs"),
        ("E9_E_class_balanced", BACKEND_DIR / "data" / "sushi_v7_bal", "E9-D + minority class oversampling balancing"),
    ]

    v7_eval_yaml = make_abs_yaml(BACKEND_DIR / "data" / "sushi_v7_remediated", "v7_eval")

    checkpoint_manifests = {}
    val_results = {}
    test_results = {}

    for exp_name, ds_dir, desc in experiments:
        print(f"\n=== Training {exp_name} ({desc}) ===")
        train_yaml = make_abs_yaml(ds_dir, exp_name)
        model = YOLO(str(BASE_WEIGHTS))
        model.train(
            data=str(train_yaml),
            epochs=20,
            patience=10,
            batch=16,
            imgsz=640,
            optimizer="AdamW",
            lr0=0.001,
            seed=42,
            workers=2,
            cache=False,
            amp=True,
            project=str(RUNS_DIR),
            name=exp_name,
            exist_ok=True,
            verbose=False,
        )
        best_pt = RUNS_DIR / exp_name / "weights" / "best.pt"
        checkpoint_manifests[exp_name] = {
            "weights_path": str(best_pt.relative_to(PROJECT_ROOT)),
            "sha256": sha256_file(best_pt),
            "size_bytes": best_pt.stat().st_size,
            "initial_weights": "backend/weights/yolov8n.pt",
            "dataset": str(ds_dir.relative_to(PROJECT_ROOT)),
            "description": desc,
        }
        print(f"Evaluating {exp_name} on valid...")
        val_results[exp_name] = eval_model(best_pt, v7_eval_yaml, "val")
        print(f"Evaluating {exp_name} on test_internal...")
        test_results[exp_name] = eval_model(best_pt, v7_eval_yaml, "test")

    # Evaluate E8 on remediated v7 valid & test_internal for fair apple-to-apple comparison
    print("\n=== Evaluating E8_unified_21class_v7 on sushi_v7_remediated ===")
    val_results["E8_baseline"] = eval_model(E8_WEIGHTS, v7_eval_yaml, "val")
    test_results["E8_baseline"] = eval_model(E8_WEIGHTS, v7_eval_yaml, "test")

    # Select best E9 candidate STRICTLY on valid mAP50 (with gunkan_nori AP50 tie-breaker)
    e9_names = [e[0] for e in experiments]
    best_e9 = max(
        e9_names,
        key=lambda n: (
            val_results[n]["map50"],
            val_results[n]["per_class"].get("gunkan_nori", {}).get("ap50", 0.0),
        ),
    )

    summary = {
        "selected_e9_candidate_by_valid": best_e9,
        "valid_metrics": val_results,
        "test_internal_v7_metrics": test_results,
    }
    (EVAL_OUT_DIR / "evaluation_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    (MANIFESTS_DIR / "model_comparison.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    (MANIFESTS_DIR / "checkpoint_manifests.json").write_text(json.dumps(checkpoint_manifests, indent=2), encoding="utf-8")

    # Ablation CSV
    ablation_rows = []
    for name in ["E8_baseline"] + e9_names:
        vm = val_results[name]
        tm = test_results[name]
        ablation_rows.append({
            "model": name,
            "val_map50": round(vm["map50"] * 100, 2),
            "val_map50_95": round(vm["map50_95"] * 100, 2),
            "val_gunkan_nori_ap50": round(vm["per_class"].get("gunkan_nori", {}).get("ap50", 0.0) * 100, 2),
            "test_map50": round(tm["map50"] * 100, 2),
            "test_map50_95": round(tm["map50_95"] * 100, 2),
            "test_precision": round(tm["precision"] * 100, 2),
            "test_recall": round(tm["recall"] * 100, 2),
            "test_f1": round(tm["f1"] * 100, 2),
            "test_plain_inari_ap50": round(tm["per_class"].get("plain_inari", {}).get("ap50", 0.0) * 100, 2),
            "test_tobiko_gunkan_ap50": round(tm["per_class"].get("tobiko_gunkan", {}).get("ap50", 0.0) * 100, 2),
            "latency_ms": tm["speed_inference_ms"],
        })
    with open(TABLES_DIR / "ablation_study.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(ablation_rows[0].keys()))
        w.writeheader()
        w.writerows(ablation_rows)

    # Per-class CSV comparing E8 vs best_e9 on test_internal
    e8_pc = test_results["E8_baseline"]["per_class"]
    e9_pc = test_results[best_e9]["per_class"]
    pc_rows = []
    reg_rows = []
    for cname in sorted(set(e8_pc.keys()) | set(e9_pc.keys())):
        e8_ap = round(e8_pc.get(cname, {}).get("ap50", 0.0) * 100, 2)
        e9_ap = round(e9_pc.get(cname, {}).get("ap50", 0.0) * 100, 2)
        delta = round(e9_ap - e8_ap, 2)
        pc_rows.append({
            "class_name": cname,
            "e8_test_ap50": e8_ap,
            "e8_test_prec": round(e8_pc.get(cname, {}).get("precision", 0.0) * 100, 2),
            "e8_test_rec": round(e8_pc.get(cname, {}).get("recall", 0.0) * 100, 2),
            "best_e9_model": best_e9,
            "e9_test_ap50": e9_ap,
            "e9_test_prec": round(e9_pc.get(cname, {}).get("precision", 0.0) * 100, 2),
            "e9_test_rec": round(e9_pc.get(cname, {}).get("recall", 0.0) * 100, 2),
            "delta_ap50_pp": delta,
        })
        if delta < -2.0:
            reg_rows.append({"class_name": cname, "e8_ap50": e8_ap, "e9_ap50": e9_ap, "delta_pp": delta})

    with open(TABLES_DIR / "per_class_metrics.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(pc_rows[0].keys()))
        w.writeheader()
        w.writerows(pc_rows)
    with open(TABLES_DIR / "class_regression_report.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["class_name", "e8_ap50", "e9_ap50", "delta_pp"])
        w.writeheader()
        w.writerows(reg_rows)

    print("\n=== ALL E9 EXPERIMENTS & EVALUATIONS COMPLETE ===")
    print("Selected E9 candidate (by valid):", best_e9)
    for r in ablation_rows:
        print(r)


if __name__ == "__main__":
    main()

