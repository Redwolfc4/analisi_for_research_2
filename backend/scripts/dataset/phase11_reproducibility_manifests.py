#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Task 1.1.8: Scientific Reproducibility & E9-D Training Dataset Manifest
=======================================================================
Generates complete manifests for sushi_v7_syn (E9-D training), valid, and
test_internal, plus portable YAML configs (zero /tmp or absolute mount paths).
"""

import csv
import hashlib
import json
from pathlib import Path

import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[3]
BACKEND_DIR = PROJECT_ROOT / "backend"
V7_SYN = BACKEND_DIR / "data" / "sushi_v7_syn"
V7_REM = BACKEND_DIR / "data" / "sushi_v7_remediated"
OUT_DIR = PROJECT_ROOT / "docs" / "07_final_scientific_closure" / "phase_01_1_scientific_gap_closure"
TABLES_DIR = OUT_DIR / "tables"
MANIFESTS_DIR = OUT_DIR / "manifests"
CONFIGS_DIR = OUT_DIR / "configurations"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def build_split_manifest(ds_dir: Path, split: str, out_csv: Path) -> dict:
    rows = []
    imgs = sorted((ds_dir / split / "images").glob("*"))
    for ip in imgs:
        lp = ds_dir / split / "labels" / f"{ip.stem}.txt"
        prov = "SYNTHETIC_GENERATED_IMAGE" if ip.name.startswith("syn_") else ("AUGMENTED_DERIVATIVE" if ip.name.startswith("aug_") else "REAL_DATASET_IMAGE")
        cids = []
        if lp.exists():
            cids = [int(ln.split()[0]) for ln in lp.read_text(encoding="utf-8").splitlines() if ln.strip()]
        rows.append({
            "dataset_id": ds_dir.name,
            "split": split,
            "filename": ip.name,
            "image_sha256": sha256_file(ip),
            "label_sha256": sha256_file(lp) if lp.exists() else "",
            "provenance": prov,
            "instance_count": len(cids),
            "class_ids": ",".join(map(str, sorted(set(cids)))),
        })
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    return {"split": split, "image_count": len(rows), "manifest_sha256": sha256_file(out_csv)}


def main() -> None:
    TABLES_DIR.mkdir(parents=True, exist_ok=True)
    MANIFESTS_DIR.mkdir(parents=True, exist_ok=True)
    CONFIGS_DIR.mkdir(parents=True, exist_ok=True)

    tr_info = build_split_manifest(V7_SYN, "train", TABLES_DIR / "training_dataset_manifest.csv")
    va_info = build_split_manifest(V7_REM, "valid", TABLES_DIR / "validation_dataset_manifest.csv")
    te_info = build_split_manifest(V7_REM, "test_internal", TABLES_DIR / "test_dataset_manifest.csv")

    # Portable Training & Evaluation YAML configs (relative paths only!)
    portable_train_cfg = {
        "model": "backend/weights/yolov8n.pt",
        "data": "backend/data/sushi_v7_syn/data.yaml",
        "epochs": 20,
        "patience": 10,
        "batch": 16,
        "imgsz": 640,
        "optimizer": "AdamW",
        "lr0": 0.001,
        "seed": 42,
        "workers": 2,
        "cache": False,
        "amp": True,
        "project": "backend/runs/sushi",
        "name": "E9_D_synthetic_expansion",
    }
    (CONFIGS_DIR / "portable_training_config.yaml").write_text(yaml.safe_dump(portable_train_cfg, sort_keys=False), encoding="utf-8")

    portable_eval_cfg = {
        "weights": "backend/runs/sushi/E9_D_synthetic_expansion/weights/best.pt",
        "data": "backend/data/sushi_v7_remediated/data.yaml",
        "split": "test",
        "imgsz": 640,
        "batch": 16,
        "workers": 2,
    }
    (CONFIGS_DIR / "portable_evaluation_config.yaml").write_text(yaml.safe_dump(portable_eval_cfg, sort_keys=False), encoding="utf-8")

    sci_lock_v2 = {
        "lock_version": "2.0.0-phase1.1",
        "active_model_id": "E9_D_synthetic_expansion",
        "checkpoint_path": "backend/runs/sushi/E9_D_synthetic_expansion/weights/best.pt",
        "checkpoint_sha256": sha256_file(BACKEND_DIR / "runs" / "sushi" / "E9_D_synthetic_expansion" / "weights" / "best.pt"),
        "training_dataset": {"name": "sushi_v7_syn", **tr_info},
        "validation_dataset": {"name": "sushi_v7_remediated", **va_info},
        "internal_test_dataset": {"name": "sushi_v7_remediated", **te_info},
        "model_output_classes": 21,
        "evaluated_classes_internal_test": 20,
        "unsupported_classes_internal_test": ["gunkan_nori"],
    }
    (MANIFESTS_DIR / "scientific_lock_manifest_v2.json").write_text(json.dumps(sci_lock_v2, indent=2), encoding="utf-8")
    print("Task 1.1.8 Manifests & Portable Configs Generated:", json.dumps(sci_lock_v2, indent=2))


if __name__ == "__main__":
    main()

