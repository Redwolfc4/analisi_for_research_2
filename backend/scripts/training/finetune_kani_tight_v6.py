#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Fine-tune Unified 21-Class Model with Pure Physical Sushi Boundaries
====================================================================
Locks Bottom Kani to y=445 (0px black plate / gold ring overshoot)
- Starting weights: backend/runs/sushi/E7_unified_21class_v6/weights/best.pt
- Target weights: backend/runs/sushi/E8_unified_21class_v7/weights/best.pt
- Epochs: 15 (fast convergence on RTX 3080)
- close_mosaic: 15 (pure unaugmented geometry)
- box: 10.0, dfl: 2.5
"""

import sys
import logging
from pathlib import Path
from ultralytics import YOLO

PROJECT_ROOT = Path(__file__).resolve().parents[3]
DATA_YAML = PROJECT_ROOT / "backend" / "data" / "sushi_v6_curated" / "data.yaml"
OUTPUT_DIR = PROJECT_ROOT / "backend" / "runs" / "sushi"
BASE_MODEL = OUTPUT_DIR / "E7_unified_21class_v6" / "weights" / "best.pt"

def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
    logger = logging.getLogger("FineTuneV7")
    
    logger.info("Initializing Fine-Tuning for Pure Physical Boundaries...")
    model = YOLO(str(BASE_MODEL))
    
    results = model.train(
        data=str(DATA_YAML),
        epochs=15,
        patience=10,
        batch=16,
        imgsz=640,
        device="0",
        workers=4,
        project=str(OUTPUT_DIR),
        name="E8_unified_21class_v7",
        exist_ok=True,
        optimizer="AdamW",
        lr0=0.0003,
        lrf=0.01,
        weight_decay=0.0005,
        seed=42,
        deterministic=True,
        box=10.0,
        dfl=2.5,
        close_mosaic=15,
        mosaic=0.0, # Disable mosaic completely for pure edge learning
        mixup=0.0,
        scale=0.2,
        plots=True,
        save=True,
        verbose=True,
    )
    
    logger.info("Fine-tuning completed successfully!")
    best_weights = OUTPUT_DIR / "E8_unified_21class_v7" / "weights" / "best.pt"
    logger.info(f"New Best Weights: {best_weights} (exists: {best_weights.exists()})")
    return 0

if __name__ == "__main__":
    sys.exit(main())

