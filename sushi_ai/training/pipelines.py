#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experiment Training Pipelines for Sushi AI.
Implements:
  - E1: Baseline Private11 (Dish-Level Detector)
  - E2: Two-Stage Transfer Learning (Public10 Pre-training -> Private11 Fine-tuning)
  - E3: Standalone Public10 (Ingredient/Topping Detector)
"""

import sys
import argparse
import logging
from pathlib import Path
from typing import List, Optional

from sushi_ai.core.config import load_config
from sushi_ai.training.trainer import YoloExperimentTrainer

logger = logging.getLogger("Sushi_AI.Pipelines")


def run_e1_pipeline(args: Optional[List[str]] = None) -> Optional[Path]:
    """Execute or dry-run Experiment E1 (Baseline Private11)."""
    parser = argparse.ArgumentParser(description="Train Baseline YOLOv8 on Private11 Sushi Dataset")
    parser.add_argument("--config", type=str, default="configs/experiment_config.yaml", help="Path to config YAML")
    parser.add_argument("--weights", type=str, default=None, help="Initial weights")
    parser.add_argument("--epochs", type=int, default=None, help="Epoch count")
    parser.add_argument("--batch-size", type=int, default=None, help="Batch size")
    parser.add_argument("--imgsz", type=int, default=None, help="Image resolution")
    parser.add_argument("--device", type=str, default=None, help="Device ('0' or 'cpu')")
    parser.add_argument("--name", type=str, default=None, help="Run name")
    parser.add_argument("--seed", type=int, default=None, help="Random seed for reproducibility")
    parser.add_argument("--pilot", action="store_true", help="Pilot mode (5 epochs, batch 4)")
    parser.add_argument("--dry-run", action="store_true", help="Audit mode without training")
    parsed = parser.parse_args(args)

    logging.basicConfig(
        level=logging.INFO,
        format="[%(asctime)s] [%(levelname)s] [E1-Private11] %(message)s",
        handlers=[logging.StreamHandler(sys.stdout)],
        force=True,
    )

    workspace_root = Path.cwd()
    cfg_file = workspace_root / parsed.config if not Path(parsed.config).is_absolute() else Path(parsed.config)
    cfg = load_config(cfg_file)

    e1_cfg = cfg["experiments"]["E1_private11"]
    hw_cfg = cfg.get("hardware", {})
    ds_path = workspace_root / cfg["datasets"]["private11"]["yaml_path"]

    base_model = parsed.weights or e1_cfg.get("base_model", "weights/yolov8n.pt")
    if parsed.pilot:
        epochs = parsed.epochs or e1_cfg.get("pilot_epochs", 5)
        batch_size = parsed.batch_size or e1_cfg.get("fallback_batch_size", 4)
        run_name = parsed.name or "E1_pilot_private11"
    else:
        epochs = parsed.epochs or e1_cfg.get("epochs", 60)
        batch_size = parsed.batch_size or e1_cfg.get("batch_size", 8)
        run_name = parsed.name or e1_cfg.get("output_dir_full", "runs/sushi/E1_full_private11").split("/")[-1]

    output_dir = workspace_root / "runs/sushi" / run_name
    seed = parsed.seed if parsed.seed is not None else cfg.get("project_meta", {}).get("seed", 42)

    trainer = YoloExperimentTrainer(
        base_model=base_model,
        dataset_yaml=ds_path,
        output_dir=output_dir,
        epochs=epochs,
        batch_size=batch_size,
        imgsz=parsed.imgsz or e1_cfg.get("imgsz", 640),
        device=parsed.device or hw_cfg.get("device", "0"),
        workers=hw_cfg.get("workers", 2),
        seed=seed,
        patience=e1_cfg.get("patience", 15),
        optimizer=e1_cfg.get("optimizer", "AdamW"),
        lr0=e1_cfg.get("lr0", 0.001),
        lrf=e1_cfg.get("lrf", 0.01),
        dry_run=parsed.dry_run,
    )

    return trainer.train("EKSPERIMEN E1: BASELINE PRIVATE11 (11 KELAS HIDANGAN)")


def run_e2_pipeline(args: Optional[List[str]] = None) -> Optional[Path]:
    """Execute or dry-run Experiment E2 (Two-Stage Transfer Learning)."""
    parser = argparse.ArgumentParser(description="Two-Stage Transfer Learning Public10 -> Private11")
    parser.add_argument("--config", type=str, default="configs/experiment_config.yaml", help="Path to config YAML")
    parser.add_argument("--stage", type=str, default="all", choices=["1", "2", "all"], help="Stage 1, 2, or both")
    parser.add_argument("--device", type=str, default=None, help="Device index")
    parser.add_argument("--epochs", type=int, default=None, help="Override epoch count")
    parser.add_argument("--batch-size", type=int, default=None, help="Override batch size")
    parser.add_argument("--patience", type=int, default=None, help="Override patience")
    parser.add_argument("--name", type=str, default=None, help="Override run name")
    parser.add_argument("--freeze", type=int, default=None, help="Backbone layers to freeze")
    parser.add_argument("--seed", type=int, default=None, help="Random seed for reproducibility")
    parser.add_argument("--pilot", action="store_true", help="Pilot mode")
    parser.add_argument("--dry-run", action="store_true", help="Audit mode without training")
    parsed = parser.parse_args(args)

    logging.basicConfig(
        level=logging.INFO,
        format="[%(asctime)s] [%(levelname)s] [E2-Transfer] %(message)s",
        handlers=[logging.StreamHandler(sys.stdout)],
        force=True,
    )

    workspace_root = Path.cwd()
    cfg_file = workspace_root / parsed.config if not Path(parsed.config).is_absolute() else Path(parsed.config)
    cfg = load_config(cfg_file)

    e2_cfg = cfg["experiments"]["E2_transfer"]
    hw_cfg = cfg.get("hardware", {})
    device = parsed.device or hw_cfg.get("device", "0")
    seed = parsed.seed if parsed.seed is not None else cfg.get("project_meta", {}).get("seed", 42)

    last_weights = None

    # Stage 1: Public10 pre-training
    if parsed.stage in ("1", "all"):
        s1_cfg = e2_cfg["stage1"]
        ds_yaml = workspace_root / cfg["datasets"]["public10"]["yaml_path"]
        epochs = parsed.epochs or (s1_cfg.get("pilot_epochs", 5) if parsed.pilot else s1_cfg.get("epochs", 60))
        batch_size = parsed.batch_size or (s1_cfg.get("fallback_batch_size", 4) if parsed.pilot else s1_cfg.get("batch_size", 8))
        out_name = parsed.name if (parsed.name and parsed.stage == "1") else s1_cfg.get("output_dir", "runs/sushi/E2_stage1_public10")
        output_dir = workspace_root / out_name

        trainer_s1 = YoloExperimentTrainer(
            base_model=s1_cfg.get("base_model", "weights/yolov8n.pt"),
            dataset_yaml=ds_yaml,
            output_dir=output_dir,
            epochs=epochs,
            batch_size=batch_size,
            imgsz=s1_cfg.get("imgsz", 640),
            device=device,
            workers=hw_cfg.get("workers", 2),
            seed=seed,
            patience=parsed.patience or s1_cfg.get("patience", 15),
            optimizer=s1_cfg.get("optimizer", "AdamW"),
            lr0=s1_cfg.get("lr0", 0.001),
            lrf=s1_cfg.get("lrf", 0.01),
            dry_run=parsed.dry_run,
        )
        last_weights = trainer_s1.train("E2 TAHAP 1: PRE-TRAINING PUBLIC10 (FITUR BAHAN & SEAFOOD)")

    # Stage 2: Private11 fine-tuning
    if parsed.stage in ("2", "all"):
        s2_cfg = e2_cfg["stage2"]
        ds_yaml = workspace_root / cfg["datasets"]["private11"]["yaml_path"]
        stage1_ckpt = last_weights or (workspace_root / s2_cfg.get("checkpoint_from_stage1", "runs/sushi/E2_stage1_public10/weights/best.pt"))
        epochs = parsed.epochs or (s2_cfg.get("pilot_epochs", 5) if parsed.pilot else s2_cfg.get("epochs", 60))
        batch_size = parsed.batch_size or (s2_cfg.get("fallback_batch_size", 4) if parsed.pilot else s2_cfg.get("batch_size", 8))
        freeze = parsed.freeze if parsed.freeze is not None else s2_cfg.get("freeze_layers", 0)
        out_name = parsed.name if (parsed.name and parsed.stage == "2") else s2_cfg.get("output_dir", "runs/sushi/E2_stage2_private11")
        output_dir = workspace_root / out_name

        trainer_s2 = YoloExperimentTrainer(
            base_model=str(stage1_ckpt),
            dataset_yaml=ds_yaml,
            output_dir=output_dir,
            epochs=epochs,
            batch_size=batch_size,
            imgsz=s2_cfg.get("imgsz", 640),
            device=device,
            workers=hw_cfg.get("workers", 2),
            seed=seed,
            patience=parsed.patience or s2_cfg.get("patience", 15),
            optimizer=s2_cfg.get("optimizer", "AdamW"),
            lr0=s2_cfg.get("lr0", 0.001),
            lrf=s2_cfg.get("lrf", 0.01),
            freeze_layers=freeze,
            dry_run=parsed.dry_run,
        )
        last_weights = trainer_s2.train("E2 TAHAP 2: FINE-TUNING MENUJU PRIVATE11 (HIDANGAN SUSHI)")

    return last_weights


def run_e3_pipeline(args: Optional[List[str]] = None) -> Optional[Path]:
    """Execute or dry-run Experiment E3 (Standalone Public10)."""
    parser = argparse.ArgumentParser(description="Train Standalone YOLOv8 on Public10 Ingredient Dataset")
    parser.add_argument("--config", type=str, default="configs/experiment_config.yaml", help="Path to config YAML")
    parser.add_argument("--weights", type=str, default=None, help="Initial weights")
    parser.add_argument("--epochs", type=int, default=None, help="Epoch count")
    parser.add_argument("--batch-size", type=int, default=None, help="Batch size")
    parser.add_argument("--imgsz", type=int, default=None, help="Image resolution")
    parser.add_argument("--device", type=str, default=None, help="Device ('0' or 'cpu')")
    parser.add_argument("--seed", type=int, default=None, help="Random seed for reproducibility")
    parser.add_argument("--pilot", action="store_true", help="Pilot mode")
    parser.add_argument("--dry-run", action="store_true", help="Audit mode without training")
    parsed = parser.parse_args(args)

    logging.basicConfig(
        level=logging.INFO,
        format="[%(asctime)s] [%(levelname)s] [E3-Public10] %(message)s",
        handlers=[logging.StreamHandler(sys.stdout)],
        force=True,
    )

    workspace_root = Path.cwd()
    cfg_file = workspace_root / parsed.config if not Path(parsed.config).is_absolute() else Path(parsed.config)
    cfg = load_config(cfg_file)

    e3_cfg = cfg["experiments"]["E3_public10"]
    hw_cfg = cfg.get("hardware", {})
    ds_yaml = workspace_root / cfg["datasets"]["public10"]["yaml_path"]

    base_model = parsed.weights or e3_cfg.get("base_model", "weights/yolov8n.pt")
    if parsed.pilot:
        epochs = parsed.epochs or e3_cfg.get("pilot_epochs", 5)
        batch_size = parsed.batch_size or e3_cfg.get("fallback_batch_size", 4)
    else:
        epochs = parsed.epochs or e3_cfg.get("epochs", 60)
        batch_size = parsed.batch_size or e3_cfg.get("batch_size", 8)

    output_dir = workspace_root / e3_cfg.get("output_dir", "runs/sushi/E3_standalone_public10")
    seed = parsed.seed if parsed.seed is not None else cfg.get("project_meta", {}).get("seed", 42)

    trainer = YoloExperimentTrainer(
        base_model=base_model,
        dataset_yaml=ds_yaml,
        output_dir=output_dir,
        epochs=epochs,
        batch_size=batch_size,
        imgsz=parsed.imgsz or e3_cfg.get("imgsz", 640),
        device=parsed.device or hw_cfg.get("device", "0"),
        workers=hw_cfg.get("workers", 2),
        seed=seed,
        patience=e3_cfg.get("patience", 15),
        optimizer=e3_cfg.get("optimizer", "AdamW"),
        lr0=e3_cfg.get("lr0", 0.001),
        lrf=e3_cfg.get("lrf", 0.01),
        dry_run=parsed.dry_run,
    )

    return trainer.train("EKSPERIMEN E3: STANDALONE PUBLIC10 (10 KELAS BAHAN / TOPPING)")
