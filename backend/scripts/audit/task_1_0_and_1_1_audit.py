#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Task 1.0 & 1.1: Repository Preflight, Baseline Freeze & E8 Model Integrity Audit
=================================================================================
Read-only audit generating SHA-256 manifests, environment snapshots, resource
availability, experiment inventory, and verified E8 baseline metrics.
"""

import csv
import hashlib
import json
import os
import platform
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import cv2
import fastapi
import numpy as np
import pandas as pd
import PIL
import torch
import ultralytics
import yaml
from ultralytics import YOLO

PROJECT_ROOT = Path(__file__).resolve().parents[3]
BACKEND_DIR = PROJECT_ROOT / "backend"
OUT_DIR = PROJECT_ROOT / "docs" / "07_final_scientific_closure" / "phase_01_model_dataset_lock"
MANIFESTS_DIR = OUT_DIR / "manifests"
TABLES_DIR = OUT_DIR / "tables"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def run_cmd(cmd: list[str]) -> str:
    try:
        return subprocess.check_output(cmd, cwd=PROJECT_ROOT, stderr=subprocess.STDOUT, text=True).strip()
    except Exception as e:
        return f"ERROR: {e}"


def main() -> None:
    MANIFESTS_DIR.mkdir(parents=True, exist_ok=True)
    TABLES_DIR.mkdir(parents=True, exist_ok=True)
    now_iso = datetime.now(timezone.utc).isoformat()

    # 1. Environment Snapshot
    env_snapshot = {
        "timestamp": now_iso,
        "os": platform.platform(),
        "python": platform.python_version(),
        "torch": torch.__version__,
        "cuda_available": torch.cuda.is_available(),
        "cuda_version": torch.version.cuda,
        "cuda_device": torch.cuda.get_device_name(0) if torch.cuda.is_available() else None,
        "ultralytics": ultralytics.__version__,
        "opencv": cv2.__version__,
        "pillow": PIL.__version__,
        "numpy": numpy.__version__ if hasattr(locals(), "numpy") else np.__version__,
        "pandas": pd.__version__,
        "fastapi": fastapi.__version__,
    }
    (MANIFESTS_DIR / "environment_snapshot.json").write_text(json.dumps(env_snapshot, indent=2), encoding="utf-8")

    # 2. Resource Availability
    gpu_info = run_cmd(["nvidia-smi", "--query-gpu=name,memory.total,memory.free,driver_version", "--format=csv,noheader"])
    disk_usage = shutil.disk_usage(PROJECT_ROOT)
    mem_info = run_cmd(["free", "-m"])
    resource_report = {
        "timestamp": now_iso,
        "gpu_raw": gpu_info,
        "cpu_cores": os.cpu_count(),
        "disk_total_gb": round(disk_usage.total / (1024**3), 2),
        "disk_free_gb": round(disk_usage.free / (1024**3), 2),
        "ram_summary_mb": mem_info,
        "image_generation_tool": "image-generator subagent (native available)",
    }
    (MANIFESTS_DIR / "resource_availability_report.json").write_text(json.dumps(resource_report, indent=2), encoding="utf-8")

    # 3. Repository Baseline Manifest
    git_branch = run_cmd(["git", "rev-parse", "--abbrev-ref", "HEAD"])
    git_sha = run_cmd(["git", "rev-parse", "HEAD"])
    git_status = run_cmd(["git", "status", "--short"])

    key_files = [
        BACKEND_DIR / "weights" / "yolov8n.pt",
        BACKEND_DIR / "data" / "sushi_v6_curated" / "data.yaml",
        BACKEND_DIR / "data" / "schemas" / "usda_verified_nutrition_reference_v4.csv",
        BACKEND_DIR / "api" / "core" / "config.py",
        BACKEND_DIR / "api" / "routers" / "model.py",
        BACKEND_DIR / "api" / "schemas" / "model_info.py",
        BACKEND_DIR / "machine_learning" / "yolo_service.py",
        BACKEND_DIR / "runs" / "sushi" / "eval_summary.json",
        BACKEND_DIR / "runs" / "sushi" / "evaluation_report_v7" / "evaluation_summary_v7.json",
    ]

    checkpoints = sorted((BACKEND_DIR / "runs" / "sushi").glob("*/weights/best.pt"))
    all_hashed = key_files + checkpoints
    file_hashes = {}
    for p in all_hashed:
        if p.exists():
            rel = str(p.relative_to(PROJECT_ROOT))
            file_hashes[rel] = {
                "sha256": sha256_file(p),
                "size_bytes": p.stat().st_size,
            }

    repo_manifest = {
        "timestamp": now_iso,
        "git_branch": git_branch,
        "git_commit_sha": git_sha,
        "git_working_tree_clean": len(git_status) == 0,
        "git_status_short": git_status,
        "protected_historical_artifacts": [str(p.relative_to(PROJECT_ROOT)) for p in checkpoints],
        "file_hashes": file_hashes,
    }
    (MANIFESTS_DIR / "repository_baseline_manifest.json").write_text(json.dumps(repo_manifest, indent=2), encoding="utf-8")

    # 4. Experiment Inventory CSV
    exp_rows = []
    for run_dir in sorted((BACKEND_DIR / "runs" / "sushi").iterdir()):
        if not run_dir.is_dir():
            continue
        best_pt = run_dir / "weights" / "best.pt"
        results_csv = run_dir / "results.csv"
        args_yaml = run_dir / "args.yaml"
        if not (best_pt.exists() or results_csv.exists()):
            continue
        epochs = ""
        best_val_map50 = ""
        best_val_map50_95 = ""
        if results_csv.exists():
            df = pd.read_csv(results_csv)
            df.columns = [c.strip() for c in df.columns]
            epochs = int(len(df))
            if "metrics/mAP50(B)" in df.columns:
                best_val_map50 = round(float(df["metrics/mAP50(B)"].max()), 5)
            if "metrics/mAP50-95(B)" in df.columns:
                best_val_map50_95 = round(float(df["metrics/mAP50-95(B)"].max()), 5)
        exp_rows.append({
            "experiment": run_dir.name,
            "has_best_pt": best_pt.exists(),
            "best_pt_size_mb": round(best_pt.stat().st_size / (1024 * 1024), 2) if best_pt.exists() else 0,
            "best_pt_sha256": sha256_file(best_pt) if best_pt.exists() else "",
            "epochs_logged": epochs,
            "best_val_map50": best_val_map50,
            "best_val_map50_95": best_val_map50_95,
            "has_args_yaml": args_yaml.exists(),
        })

    with open(TABLES_DIR / "experiment_inventory.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(exp_rows[0].keys()))
        writer.writeheader()
        writer.writerows(exp_rows)

    # 5. Task 1.1: E8 Checkpoint & Integrity Audit
    e8_dir = BACKEND_DIR / "runs" / "sushi" / "E8_unified_21class_v7"
    e8_pt = e8_dir / "weights" / "best.pt"
    e8_args = yaml.safe_load((e8_dir / "args.yaml").read_text(encoding="utf-8"))
    e8_results = pd.read_csv(e8_dir / "results.csv")
    e8_results.columns = [c.strip() for c in e8_results.columns]

    yolo_e8 = YOLO(str(e8_pt))
    total_params = sum(p.numel() for p in yolo_e8.model.parameters())
    model_names = {int(k): str(v) for k, v in yolo_e8.names.items()}

    e8_ckpt_manifest = {
        "timestamp": now_iso,
        "checkpoint_path": str(e8_pt.relative_to(PROJECT_ROOT)),
        "sha256": sha256_file(e8_pt),
        "size_bytes": e8_pt.stat().st_size,
        "architecture": "YOLOv8n",
        "parameter_count": int(total_params),
        "class_count": len(model_names),
        "class_names": model_names,
    }
    (MANIFESTS_DIR / "e8_checkpoint_manifest.json").write_text(json.dumps(e8_ckpt_manifest, indent=2), encoding="utf-8")

    # E8 Lineage
    e8_lineage = {
        "experiment": "E8_unified_21class_v7",
        "initial_weights": str(e8_args.get("model")),
        "dataset_yaml": str(e8_args.get("data")),
        "epochs": int(e8_args.get("epochs", 15)),
        "batch": int(e8_args.get("batch", 16)),
        "imgsz": int(e8_args.get("imgsz", 640)),
        "optimizer": str(e8_args.get("optimizer")),
        "lr0": float(e8_args.get("lr0", 0.0003)),
        "seed": int(e8_args.get("seed", 42)),
        "lineage_chain": [
            "yolov8n.pt (COCO pretrained)",
            "E4_unified_20class_v3",
            "E5_unified_21class_v4",
            "E6_unified_21class_v5",
            "E7_unified_21class_v6",
            "E8_unified_21class_v7",
        ],
    }
    (MANIFESTS_DIR / "e8_training_lineage.json").write_text(json.dumps(e8_lineage, indent=2), encoding="utf-8")

    # E8 Class Mapping vs Dataset YAML vs Nutrition Schema v4
    v6_yaml = yaml.safe_load((BACKEND_DIR / "data" / "sushi_v6_curated" / "data.yaml").read_text(encoding="utf-8"))
    yaml_names = {int(k): str(v) for k, v in v6_yaml["names"].items()}
    schema_df = pd.read_csv(BACKEND_DIR / "data" / "schemas" / "usda_verified_nutrition_reference_v4.csv")
    schema_classes = set(schema_df["canonical_class"].astype(str).str.strip())

    missing_in_schema = sorted(set(model_names.values()) - schema_classes)
    e8_class_mapping = {
        "model_head_matches_v6_yaml": model_names == yaml_names,
        "model_class_count": len(model_names),
        "yaml_class_count": len(yaml_names),
        "nutrition_schema_v4_count": len(schema_classes),
        "missing_in_nutrition_schema_v4": missing_in_schema,
        "classes": model_names,
    }
    (MANIFESTS_DIR / "e8_class_mapping.json").write_text(json.dumps(e8_class_mapping, indent=2), encoding="utf-8")

    # E8 Verified Metrics (Historical Val + Test v7)
    best_row = e8_results.loc[e8_results["metrics/mAP50(B)"].idxmax()]
    last_row = e8_results.iloc[-1]
    eval_v7 = json.loads((BACKEND_DIR / "runs" / "sushi" / "evaluation_report_v7" / "evaluation_summary_v7.json").read_text(encoding="utf-8"))

    e8_verified_metrics = {
        "validation_peak_epoch": int(best_row["epoch"]),
        "validation_peak": {
            "mAP50": round(float(best_row["metrics/mAP50(B)"]), 5),
            "mAP50_95": round(float(best_row["metrics/mAP50-95(B)"]), 5),
            "precision": round(float(best_row["metrics/precision(B)"]), 5),
            "recall": round(float(best_row["metrics/recall(B)"]), 5),
        },
        "validation_final_epoch": int(last_row["epoch"]),
        "validation_final": {
            "mAP50": round(float(last_row["metrics/mAP50(B)"]), 5),
            "mAP50_95": round(float(last_row["metrics/mAP50-95(B)"]), 5),
            "precision": round(float(last_row["metrics/precision(B)"]), 5),
            "recall": round(float(last_row["metrics/recall(B)"]), 5),
        },
        "internal_test_v7": eval_v7["overall_metrics"],
    }
    (MANIFESTS_DIR / "e8_verified_metrics.json").write_text(json.dumps(e8_verified_metrics, indent=2), encoding="utf-8")

    print("Task 1.0 & 1.1 artifacts generated successfully!")
    print("E8 SHA-256:", e8_ckpt_manifest["sha256"])
    print("E8 params:", total_params, "classes:", len(model_names))
    print("Missing in nutrition schema v4:", missing_in_schema)


if __name__ == "__main__":
    main()

