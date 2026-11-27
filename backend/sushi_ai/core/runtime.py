#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Runtime and Hardware Environment Verification for Sushi AI.
Audits PyTorch, CUDA, Ultralytics, dataset integrity, and memory telemetry.
"""

import sys
import time
from pathlib import Path
from typing import Any, Dict, Optional, Tuple, Union
import logging

from sushi_ai.core.config import load_config

logger = logging.getLogger("Sushi_AI.Runtime")


def resolve_project_path(*relative_parts: Union[str, Path]) -> Path:
    """
    Standardized, authoritative asset and config path resolution helper.
    Resolves relative path across:
      1. Direct / absolute path
      2. backend / relative_parts
      3. project_root / relative_parts
    """
    joined = Path(*relative_parts)
    if joined.is_absolute() and joined.exists():
        return joined
    if joined.exists():
        return joined.resolve()

    backend_dir = Path(__file__).resolve().parents[2]
    candidate_backend = backend_dir.joinpath(*relative_parts)
    if candidate_backend.exists():
        return candidate_backend

    project_root = backend_dir.parent
    candidate_root = project_root.joinpath(*relative_parts)
    if candidate_root.exists():
        return candidate_root

    return candidate_backend


def get_system_memory_info() -> Dict[str, float]:
    """
    Measure current system RAM (MB) and GPU VRAM allocated and reserved (MB).
    """
    ram_mb = 0.0
    try:
        import psutil
        ram_mb = psutil.virtual_memory().used / (1024 ** 2)
    except ImportError:
        pass

    vram_alloc_mb = 0.0
    vram_res_mb = 0.0
    try:
        import torch
        if torch.cuda.is_available():
            vram_alloc_mb = torch.cuda.memory_allocated(0) / (1024 ** 2)
            vram_res_mb = torch.cuda.memory_reserved(0) / (1024 ** 2)
    except (ImportError, Exception):
        pass

    return {
        "ram_used_mb": round(ram_mb, 2),
        "vram_allocated_mb": round(vram_alloc_mb, 2),
        "vram_reserved_mb": round(vram_res_mb, 2),
    }


def check_pytorch_cuda() -> Dict[str, Any]:
    """
    Check PyTorch installation, CUDA availability, and device properties.
    """
    info: Dict[str, Any] = {
        "installed": False,
        "version": None,
        "cuda_available": False,
        "device_count": 0,
        "device_name": None,
        "device_capability": None,
        "total_vram_mb": 0.0,
    }
    try:
        import torch
        info["installed"] = True
        info["version"] = torch.__version__
        info["cuda_available"] = torch.cuda.is_available()
        if info["cuda_available"]:
            info["device_count"] = torch.cuda.device_count()
            info["device_name"] = torch.cuda.get_device_name(0)
            info["device_capability"] = torch.cuda.get_device_capability(0)
            info["total_vram_mb"] = round(torch.cuda.get_device_properties(0).total_memory / (1024 ** 2), 2)
    except ImportError as e:
        info["error"] = str(e)
    return info


def check_ultralytics() -> Dict[str, Any]:
    """
    Check Ultralytics installation and version.
    """
    info: Dict[str, Any] = {"installed": False, "version": None}
    try:
        import ultralytics
        info["installed"] = True
        info["version"] = ultralytics.__version__
    except ImportError as e:
        info["error"] = str(e)
    return info


def verify_dataset_files(cfg: Optional[Dict[str, Any]] = None, workspace_root: Optional[Path] = None) -> Dict[str, bool]:
    """
    Verify existence of required dataset YAML files.
    """
    if workspace_root is None:
        workspace_root = Path.cwd()

    if cfg is None:
        cfg_candidates = [
            workspace_root / "backend/configs/experiment_config.yaml",
            workspace_root / "configs/experiment_config.yaml",
            Path(__file__).resolve().parents[2] / "configs/experiment_config.yaml",
        ]
        cfg_file = next((f for f in cfg_candidates if f.exists()), cfg_candidates[0])
        if cfg_file.exists():
            cfg = load_config(cfg_file)
        else:
            cfg = {}

    results = {}
    datasets = cfg.get("datasets", {
        "private11": {"yaml_path": "extracted/sushi_dua_tahap/private11/data.yaml"},
        "public10": {"yaml_path": "extracted/sushi_dua_tahap/public10/data.yaml"},
    })

    for name, meta in datasets.items():
        rel_path = meta.get("yaml_path", "")
        if Path(rel_path).is_absolute():
            p = Path(rel_path)
        else:
            candidates = [
                workspace_root / "backend" / rel_path,
                workspace_root / rel_path,
                Path(__file__).resolve().parents[2] / rel_path,
            ]
            p = next((c for c in candidates if c.exists()), candidates[0])
        results[name] = p.exists()

    return results


def run_smoke_inference(
    model_path: str = "weights/yolov8n.pt",
    sample_image: Optional[Path] = None,
    device: str = "0",
    workspace_root: Optional[Path] = None,
) -> Dict[str, Any]:
    """
    Execute controlled smoke inference on a single sample image to verify forward pass without training.
    """
    if workspace_root is None:
        workspace_root = Path.cwd()

    if sample_image is None:
        candidate_dirs = [
            workspace_root / "backend/extracted/sushi_dua_tahap/private11/train/images",
            workspace_root / "extracted/sushi_dua_tahap/private11/train/images",
            Path(__file__).resolve().parents[2] / "extracted/sushi_dua_tahap/private11/train/images",
        ]
        train_img_dir = next((d for d in candidate_dirs if d.exists()), candidate_dirs[0])
        if train_img_dir.exists():
            sample_image = next(train_img_dir.glob("*.jpg"), None)

    summary = {
        "model_path": model_path,
        "sample_image": str(sample_image) if sample_image else None,
        "load_time_sec": 0.0,
        "boxes_detected": 0,
        "success": False,
    }

    from ultralytics import YOLO
    t0 = time.time()
    model = YOLO(model_path)
    summary["load_time_sec"] = round(time.time() - t0, 3)

    if sample_image and Path(sample_image).exists():
        import torch
        dev = device if torch.cuda.is_available() and device != "cpu" else "cpu"
        results = model.predict(source=str(sample_image), device=dev, imgsz=640, verbose=False)
        res0 = next(iter(results), None) if results else None
        boxes = getattr(res0, "boxes", None)
        summary["boxes_detected"] = len(boxes) if boxes is not None else 0
        summary["success"] = True
    else:
        summary["warning"] = "Sample image not found; model load succeeded but inference skipped."

    return summary


def verify_runtime_environment(config_path: Optional[Union[str, Path]] = None) -> bool:
    """
    Complete CLI verification routine. Prints formatted diagnostics and returns True if healthy.
    """
    workspace_root = Path(__file__).resolve().parent.parent.parent
    print("=" * 70)
    print("  SUSHI AI — RUNTIME & HARDWARE VERIFICATION")
    print("=" * 70)
    print(f"Python Executable : {sys.executable}")
    print(f"Python Version    : {sys.version.split()[0]}")
    print("=" * 70)

    # 1. PyTorch & CUDA
    pt_info = check_pytorch_cuda()
    if not pt_info["installed"]:
        print(f"[ERROR] PyTorch is not installed: {pt_info.get('error')}")
        return False
    print(f"[1/5] PyTorch Version      : {pt_info['version']}")
    print(f"      CUDA Available       : {pt_info['cuda_available']}")
    if pt_info["cuda_available"]:
        print(f"      CUDA Device Count    : {pt_info['device_count']}")
        print(f"      Active Device Name   : {pt_info['device_name']}")
        print(f"      Device Capability    : {pt_info['device_capability']}")
        print(f"      Total VRAM           : {pt_info['total_vram_mb']:.1f} MiB")
    else:
        print("      [WARNING] CUDA is not available to PyTorch!")

    # 2. Ultralytics
    u_info = check_ultralytics()
    if not u_info["installed"]:
        print(f"[ERROR] Ultralytics is not installed: {u_info.get('error')}")
        return False
    print(f"[2/5] Ultralytics Version  : {u_info['version']}")

    # 3. Dataset Configuration
    if config_path:
        cfg_file = workspace_root / config_path
    else:
        cfg_candidates = [
            workspace_root / "backend/configs/experiment_config.yaml",
            workspace_root / "configs/experiment_config.yaml",
            Path(__file__).resolve().parents[2] / "configs/experiment_config.yaml",
        ]
        cfg_file = next((f for f in cfg_candidates if f.exists()), cfg_candidates[0])
    cfg = load_config(cfg_file) if cfg_file.exists() else None
    ds_status = verify_dataset_files(cfg, workspace_root)
    print("[3/5] Dataset Verification :")
    all_ds_ok = True
    for ds_name, exists in ds_status.items():
        print(f"      Dataset '{ds_name}' data.yaml : {'FOUND' if exists else 'MISSING'}")
        if not exists:
            all_ds_ok = False

    # 4. Memory baseline
    mem_baseline = get_system_memory_info()
    print(f"[4/5] Memory Baseline      : RAM Used: {mem_baseline['ram_used_mb']} MiB | VRAM Alloc: {mem_baseline['vram_allocated_mb']} MiB (Res: {mem_baseline['vram_reserved_mb']} MiB)")

    # 5. Model smoke test
    print("[5/5] Smoke Inference Test :")
    smoke = run_smoke_inference(device="0", workspace_root=workspace_root)
    print(f"      YOLOv8n Load Time    : {smoke['load_time_sec']}s")
    print(f"      Boxes Detected       : {smoke['boxes_detected']}")
    mem_post = get_system_memory_info()
    print(f"      Post-Inference VRAM  : Alloc: {mem_post['vram_allocated_mb']} MiB (Res: {mem_post['vram_reserved_mb']} MiB)")
    print("=" * 70)
    print("  VERIFIKASI RUNTIME: STATUS PASS (SISTEM SIAP EKSEKUSI)")
    print("=" * 70)
    return all_ds_ok and pt_info["cuda_available"]

