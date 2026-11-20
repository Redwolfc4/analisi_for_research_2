#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
YOLO Object Detection Service (Singleton Wrapper)
=================================================
Wraps Ultralytics YOLOv8n E2 Stage 2 model with thread-safe singleton loading.
Uses canonical Private11 class mapping from sushi_ai.core.class_mapping.
"""

import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import numpy as np
import torch
from ultralytics import YOLO

from backend.api.core.config import settings
from sushi_ai.core.class_mapping import load_canonical_private11_mapping


class YoloInferenceService:
    """Thread-safe singleton service for YOLOv8n E2 sushi detection."""

    _instance: Optional["YoloInferenceService"] = None

    def __init__(self, model_path: Optional[Path] = None):
        self.model_path = model_path or settings.MODEL_PATH
        if not self.model_path.exists():
            raise FileNotFoundError(f"YOLO model weights not found at: {self.model_path}")

        # Determine optimal device (CUDA RTX 3080 or CPU)
        self.device = "cuda:0" if torch.cuda.is_available() else "cpu"

        # Load YOLO model
        self.model = YOLO(str(self.model_path))

        # Load canonical Private11 class mapping
        self.canonical_mapping = load_canonical_private11_mapping()

    @classmethod
    def get_instance(cls, model_path: Optional[Path] = None) -> "YoloInferenceService":
        """Singleton accessor."""
        if cls._instance is None:
            cls._instance = cls(model_path=model_path)
        return cls._instance

    def predict(
        self,
        image_bgr: np.ndarray,
        conf_thresh: float = 0.25,
    ) -> Tuple[List[Dict[str, Any]], float]:
        """
        Runs object detection on a BGR image array.

        Returns:
            Tuple of (raw_detections_list, inference_duration_ms)
        """
        start_time = time.perf_counter()

        # Run inference
        results = self.model.predict(
            image_bgr,
            conf=conf_thresh,
            device=self.device,
            verbose=False,
        )

        duration_ms = (time.perf_counter() - start_time) * 1000.0

        raw_detections: List[Dict[str, Any]] = []
        if results and len(results[0].boxes) > 0:
            boxes = results[0].boxes
            for i in range(len(boxes)):
                xyxy = boxes.xyxy[i].cpu().numpy().tolist()
                cls_idx = int(boxes.cls[i].cpu().numpy())
                conf = float(boxes.conf[i].cpu().numpy())
                cls_name = self.canonical_mapping.get(
                    cls_idx, self.model.names.get(cls_idx, f"unknown_{cls_idx}")
                )

                raw_detections.append({
                    "bbox": [round(float(coord), 2) for coord in xyxy],
                    "class_id": cls_idx,
                    "class_name": cls_name,
                    "confidence": round(conf, 4),
                })

        return raw_detections, round(duration_ms, 2)

