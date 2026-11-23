#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Train Unified 21-Class Sushi YOLOv8n Model (V6 Anti-Bias Edition)
==================================================================
Key Hyperparameter Optimizations for Bounding Box Alignment:
- box=9.5: Enhanced penalty for bounding box coordinate error (sub-pixel precision)
- dfl=2.2: Sharper distribution focal loss for precise boundary localization
- close_mosaic=15: 15 epochs without mosaic to hone exact single-dish boundaries
- Negative background crops for false-positive plate suppression
- Dataset: backend/data/sushi_v6_curated/data.yaml
- Target: backend/runs/sushi/E7_unified_21class_v6/weights/best.pt
"""

import sys
import logging
from pathlib import Path
from ultralytics import YOLO

PROJECT_ROOT = Path(__file__).resolve().parents[3]
DATA_YAML = PROJECT_ROOT / "backend" / "data" / "sushi_v6_curated" / "data.yaml"
OUTPUT_DIR = PROJECT_ROOT / "backend" / "runs" / "sushi"
BASE_MODEL = PROJECT_ROOT / "backend" / "weights" / "yolov8n.pt"

def main():
    logging.basicConfig(
        level=logging.INFO,
        format="[%(asctime)s] [%(levelname)s] [Train-Unified-V6] %(message)s",
        handlers=[logging.StreamHandler(sys.stdout)],
    )
    logger = logging.getLogger("TrainUnifiedV6")
    
    logger.info("============================================================")
    logger.info("Initializing Unified YOLOv8n 21-Class Training (V6 Anti-Bias)...")
    logger.info(f"Dataset YAML: {DATA_YAML}")
    logger.info(f"Base Model: {BASE_MODEL}")
    logger.info(f"Output Directory: {OUTPUT_DIR / 'E7_unified_21class_v6'}")
    logger.info("============================================================")
    
    if not DATA_YAML.exists():
        raise FileNotFoundError(f"data.yaml not found at {DATA_YAML}")
    if not BASE_MODEL.exists():
        raise FileNotFoundError(f"Base weights not found at {BASE_MODEL}")
        
    model = YOLO(str(BASE_MODEL))
    
    results = model.train(
        data=str(DATA_YAML),
        epochs=50,
        patience=15,
        batch=16,
        imgsz=640,
        device="0",
        workers=4,
        project=str(OUTPUT_DIR),
        name="E7_unified_21class_v6",
        exist_ok=True,
        pretrained=True,
        optimizer="AdamW",
        lr0=0.001,
        lrf=0.01,
        weight_decay=0.0005,
        seed=42,
        deterministic=True,
        box=9.5,             # 25% boosted bounding box loss weight!
        dfl=2.2,             # Boosted boundary distribution focal loss!
        close_mosaic=15,     # 15 epochs of clean unaugmented box fine-tuning!
        mosaic=1.0,
        mixup=0.1,
        scale=0.5,
        perspective=0.0005,
        hsv_h=0.015,
        hsv_s=0.5,
        hsv_v=0.3,
        plots=True,
        save=True,
        verbose=True,
    )
    
    logger.info("Training V6 completed successfully!")
    best_weights = OUTPUT_DIR / "E7_unified_21class_v6" / "weights" / "best.pt"
    logger.info(f"Best model weights: {best_weights} (exists: {best_weights.exists()})")
    return 0

if __name__ == "__main__":
    sys.exit(main())

