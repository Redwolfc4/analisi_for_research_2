#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Train Unified 20-Class Sushi YOLOv8n Model
===========================================
Executes single-head 20-class training on the certified sushi_v3_curated dataset:
- Direct 20-class output detection head (eliminating catastrophic forgetting)
- Integrated hard-negative suppression for edamame, wasabi, garnish, sauce dishes
- gunkan_nori eliminated per Sub-opsi A (subsumed in B2)
- Strict hyperparameter control and deterministic seed
- Auto-validation and metric logging
"""

import sys
import logging
from pathlib import Path
from ultralytics import YOLO

PROJECT_ROOT = Path(__file__).resolve().parents[3]
DATA_YAML = PROJECT_ROOT / "backend" / "data" / "sushi_v3_curated" / "data.yaml"
OUTPUT_DIR = PROJECT_ROOT / "backend" / "runs" / "sushi"
BASE_MODEL = PROJECT_ROOT / "backend" / "weights" / "yolov8n.pt"

def main():
    logging.basicConfig(
        level=logging.INFO,
        format="[%(asctime)s] [%(levelname)s] [Train-Unified-V3] %(message)s",
        handlers=[logging.StreamHandler(sys.stdout)],
    )
    logger = logging.getLogger("TrainUnified")
    
    logger.info("Initializing Unified YOLOv8n 20-Class Training...")
    logger.info(f"Dataset YAML: {DATA_YAML}")
    logger.info(f"Base Model: {BASE_MODEL}")
    logger.info(f"Output Directory: {OUTPUT_DIR / 'E4_unified_20class_v3'}")
    
    # Initialize YOLOv8n model
    model = YOLO(str(BASE_MODEL))
    
    # Run training
    results = model.train(
        data=str(DATA_YAML),
        epochs=60,
        patience=15,
        batch=16,
        imgsz=640,
        device="0",
        workers=4,
        project=str(OUTPUT_DIR),
        name="E4_unified_20class_v3",
        exist_ok=True,
        pretrained=True,
        optimizer="AdamW",
        lr0=0.001,
        lrf=0.01,
        weight_decay=0.0005,
        seed=42,
        deterministic=True,
        close_mosaic=10,
        hsv_h=0.015,
        hsv_s=0.5,
        hsv_v=0.3,
        plots=True,
        save=True,
        verbose=True,
    )
    
    logger.info("Training completed successfully!")
    logger.info(f"Best model weights saved at: {OUTPUT_DIR / 'E4_unified_20class_v3' / 'weights' / 'best.pt'}")
    return 0

if __name__ == "__main__":
    sys.exit(main())

