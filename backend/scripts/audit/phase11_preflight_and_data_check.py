#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Task 1.1.0 & 1.1.1 Check: Phase 1.1 Baseline Freeze & Unused Local Dataset Check
"""

import hashlib
import json
import os
import platform
import shutil
import subprocess
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import cv2
import fastapi
import numpy as np
import pandas as pd
import PIL
import torch
import ultralytics

PROJECT_ROOT = Path(__file__).resolve().parents[3]
BACKEND_DIR = PROJECT_ROOT / "backend"
OUT_DIR = PROJECT_ROOT / "docs" / "07_final_scientific_closure" / "phase_01_1_scientific_gap_closure"
MANIFESTS_DIR = OUT_DIR / "manifests"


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
    now_iso = datetime.now(timezone.utc).isoformat()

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
        "numpy": np.__version__,
        "pandas": pd.__version__,
        "fastapi": fastapi.__version__,
    }
    (MANIFESTS_DIR / "environment_snapshot.json").write_text(json.dumps(env_snapshot, indent=2), encoding="utf-8")

    gpu_info = run_cmd(["nvidia-smi", "--query-gpu=name,memory.total,memory.free,driver_version", "--format=csv,noheader"])
    disk_usage = shutil.disk_usage(PROJECT_ROOT)
    resource_report = {
        "timestamp": now_iso,
        "gpu_raw": gpu_info,
        "cpu_cores": os.cpu_count(),
        "disk_total_gb": round(disk_usage.total / (1024**3), 2),
        "disk_free_gb": round(disk_usage.free / (1024**3), 2),
        "ram_summary_mb": run_cmd(["free", "-m"]),
        "image_generation_tool": "Antigravity image-generator (HTTP 429 quota limited in Phase 1)",
    }
    (MANIFESTS_DIR / "resource_availability_report.json").write_text(json.dumps(resource_report, indent=2), encoding="utf-8")

    ckpts = [
        BACKEND_DIR / "weights" / "yolov8n.pt",
        BACKEND_DIR / "runs" / "sushi" / "E8_unified_21class_v7" / "weights" / "best.pt",
        BACKEND_DIR / "runs" / "sushi" / "E9_control" / "weights" / "best.pt",
        BACKEND_DIR / "runs" / "sushi" / "E9_C_augmentation" / "weights" / "best.pt",
        BACKEND_DIR / "runs" / "sushi" / "E9_D_synthetic_expansion" / "weights" / "best.pt",
        BACKEND_DIR / "runs" / "sushi" / "E9_E_class_balanced" / "weights" / "best.pt",
    ]
    ckpt_hashes = {}
    for p in ckpts:
        if p.exists():
            ckpt_hashes[str(p.relative_to(PROJECT_ROOT))] = {
                "sha256": sha256_file(p),
                "size_bytes": p.stat().st_size,
            }

    baseline_manifest = {
        "timestamp": now_iso,
        "git_branch": run_cmd(["git", "rev-parse", "--abbrev-ref", "HEAD"]),
        "git_head_sha": run_cmd(["git", "rev-parse", "HEAD"]),
        "git_status_short": run_cmd(["git", "status", "--short"]),
        "checkpoints": ckpt_hashes,
        "datasets_present": [
            d.name for d in sorted((BACKEND_DIR / "data").iterdir()) if d.is_dir()
        ],
    }
    (MANIFESTS_DIR / "phase11_baseline_manifest.json").write_text(json.dumps(baseline_manifest, indent=2), encoding="utf-8")

    # Check local zip archives for any unused real gunkan_nori data.yaml
    for zname in ("sushi-4.v6i.yolov8.zip", "sushi.v1i.yolov8.zip"):
        zp = BACKEND_DIR / "data" / zname
        if zp.exists():
            with zipfile.ZipFile(zp, "r") as zf:
                if "data.yaml" in zf.namelist():
                    print(f"=== {zname} data.yaml ===")
                    print(zf.read("data.yaml").decode("utf-8", errors="ignore"))


if __name__ == "__main__":
    main()

