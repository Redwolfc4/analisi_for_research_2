#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unified YOLO Trainer Wrapper for Sushi AI.
Encapsulates reproducible training parameters, hardware safety limits,
and structured logging across E1, E2, and E3 pipelines.
"""

from pathlib import Path
from typing import Any, Dict, Optional, Union
import logging
import sys

logger = logging.getLogger("Sushi_AI.Trainer")


class YoloExperimentTrainer:
    """
    Manages Ultralytics YOLO training lifecycle with strict adherence to
    memory constraints, seed reproducibility, and dry-run pre-flight checks.
    """

    def __init__(
        self,
        base_model: str,
        dataset_yaml: Union[str, Path],
        output_dir: Union[str, Path],
        epochs: int = 60,
        batch_size: int = 8,
        imgsz: int = 640,
        device: str = "0",
        workers: int = 2,
        seed: int = 42,
        patience: int = 15,
        optimizer: str = "AdamW",
        lr0: float = 0.001,
        lrf: float = 0.01,
        freeze_layers: Optional[int] = None,
        dry_run: bool = False,
    ):
        self.base_model = str(base_model)
        self.dataset_yaml = Path(dataset_yaml)
        self.output_dir = Path(output_dir)
        self.epochs = epochs
        self.batch_size = batch_size
        self.imgsz = imgsz
        self.device = device
        self.workers = min(workers, 2)  # Hardware safety clamp
        self.seed = seed
        self.patience = patience
        self.optimizer = optimizer
        self.lr0 = lr0
        self.lrf = lrf
        self.freeze_layers = freeze_layers
        self.dry_run = dry_run

    def validate(self) -> None:
        """Validate paths and prerequisites before training."""
        if not self.dataset_yaml.exists():
            candidates = [
                Path(__file__).resolve().parents[2] / self.dataset_yaml,
                Path("backend") / self.dataset_yaml,
            ]
            if "extracted" in self.dataset_yaml.parts:
                idx = self.dataset_yaml.parts.index("extracted")
                subpath = Path(*self.dataset_yaml.parts[idx:])
                candidates.append(Path(__file__).resolve().parents[2] / subpath)
                candidates.append(Path("backend") / subpath)
            for c in candidates:
                if c.exists():
                    self.dataset_yaml = c
                    break

        if not self.dataset_yaml.exists():
            raise FileNotFoundError(f"Dataset YAML not found at: {self.dataset_yaml}")

    def log_plan(self, experiment_title: str) -> None:
        """Log structured experiment plan."""
        logger.info("==================================================================")
        logger.info("  %s", experiment_title)
        logger.info("==================================================================")
        logger.info("Base Model Weights : %s", self.base_model)
        logger.info("Dataset YAML       : %s (Exists: %s)", self.dataset_yaml, self.dataset_yaml.exists())
        logger.info("Total Epochs       : %d", self.epochs)
        logger.info("Batch Size         : %d", self.batch_size)
        logger.info("Image Resolution   : %d", self.imgsz)
        logger.info("Target Device      : %s", self.device)
        logger.info("Dataloader Workers : %d (RAM Safe)", self.workers)
        logger.info("Reproducibility    : seed=%d, deterministic=True", self.seed)
        logger.info("Optimizer & LR     : %s (lr0=%.4f, lrf=%.4f)", self.optimizer, self.lr0, self.lrf)
        if self.freeze_layers is not None:
            logger.info("Backbone Freeze    : %d layers", self.freeze_layers)
        logger.info("Output Directory   : %s", self.output_dir)
        logger.info("==================================================================")

    def train(self, experiment_title: str = "EXPERIMENT RUN") -> Optional[Path]:
        """
        Execute training or return dry-run mock target path.
        """
        self.validate()
        self.log_plan(experiment_title)

        target_weights = self.output_dir / "weights" / "best.pt"

        if self.dry_run:
            logger.info("[DRY-RUN] Pre-flight audit passed. Training was not executed.")
            return target_weights

        try:
            from ultralytics import YOLO
        except ImportError:
            logger.error("Ultralytics package is not installed. Training aborted.")
            sys.exit(1)

        model = YOLO(self.base_model)

        train_kwargs: Dict[str, Any] = {
            "data": str(self.dataset_yaml),
            "epochs": self.epochs,
            "batch": self.batch_size,
            "imgsz": self.imgsz,
            "device": self.device,
            "workers": self.workers,
            "seed": self.seed,
            "deterministic": True,
            "cache": False,
            "amp": True,
            "project": str(self.output_dir.parent),
            "name": self.output_dir.name,
            "patience": self.patience,
            "optimizer": self.optimizer,
            "lr0": self.lr0,
            "lrf": self.lrf,
            "save": True,
            "exist_ok": True,
            "verbose": True,
        }

        if self.freeze_layers is not None and self.freeze_layers > 0:
            train_kwargs["freeze"] = self.freeze_layers

        logger.info("Starting YOLO training...")
        model.train(**train_kwargs)
        logger.info("Training completed successfully! Target weights at: %s", target_weights)
        return target_weights

