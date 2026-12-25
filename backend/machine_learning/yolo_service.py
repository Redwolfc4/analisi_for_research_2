#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
YOLO Object Detection Service (Singleton Wrapper)
=================================================
Wraps the active Ultralytics YOLOv8n model with thread-safe singleton loading.
Class names come from the checkpoint itself.
"""

import time
from pathlib import Path
from typing import Any, Dict, List, Literal, Optional, Tuple, Union, overload
import cv2
import numpy as np
import torch
from ultralytics import YOLO

from backend.api.core.config import settings
from sushi_ai.core.class_mapping import load_canonical_private11_mapping
from sushi_ai.portion.calorie import calculate_iou_bbox


class YoloInferenceService:
    """Thread-safe singleton service for YOLOv8 sushi detection with Autonomous Adaptive Inference."""

    _instance: Optional["YoloInferenceService"] = None

    def __init__(self, model_path: Optional[Path] = None):
        self.model_path = model_path or settings.MODEL_PATH
        if not self.model_path.exists():
            raise FileNotFoundError(f"YOLO model weights not found at: {self.model_path}")

        # Determine optimal device (CUDA RTX 3080 or CPU)
        self.device = "cuda:0" if torch.cuda.is_available() else "cpu"

        # Load YOLO model
        self.model = YOLO(str(self.model_path))
        self.checkpoint_sha256 = settings.compute_sha256(self.model_path)

        # Fallback Private11 mapping (used only if model.names is absent or incomplete)
        self.canonical_mapping = load_canonical_private11_mapping()

    @classmethod
    def get_instance(cls, model_path: Optional[Path] = None) -> "YoloInferenceService":
        """Singleton accessor."""
        if cls._instance is None:
            cls._instance = cls(model_path=model_path)
        return cls._instance

    def _resolve_class_name(self, cls_idx: int) -> str:
        """Resolves class name with model.names as primary authority."""
        if hasattr(self.model, "names") and self.model.names and cls_idx in self.model.names:
            return self.model.names[cls_idx]
        return self.canonical_mapping.get(cls_idx, f"unknown_{cls_idx}")

    def _extract_detections(self, results: Any, scale: float) -> List[Dict[str, Any]]:
        """Extract normalized detection dicts from Ultralytics predict output."""
        detections: List[Dict[str, Any]] = []
        res0 = next(iter(results), None) if results else None
        boxes = getattr(res0, "boxes", None)
        if boxes is None or len(boxes) == 0:
            return detections
        for i in range(len(boxes)):
            xyxy = boxes.xyxy[i].cpu().numpy().tolist()
            cls_idx = int(boxes.cls[i].cpu().numpy())
            conf = float(boxes.conf[i].cpu().numpy())
            cls_name = self._resolve_class_name(cls_idx)
            if cls_name.startswith(settings.RESERVED_CLASS_PREFIX):  # retired IDs have no training objects
                continue
            orig_bbox = [round(float(coord) / scale, 2) for coord in xyxy]
            detections.append({
                "bbox": orig_bbox,
                "class_id": cls_idx,
                "class_name": cls_name,
                "confidence": round(conf, 4),
            })
        return self._one_class_per_piece(detections)

    @staticmethod
    def _one_class_per_piece(detections: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Class-wise NMS keeps two boxes when one piece gets two class names; keep the more confident one."""
        kept: List[Dict[str, Any]] = []
        for det in sorted(detections, key=lambda d: d["confidence"], reverse=True):
            if all(
                det["class_id"] == k["class_id"] or calculate_iou_bbox(det["bbox"], k["bbox"]) < settings.CROSS_CLASS_IOU
                for k in kept
            ):
                kept.append(det)
        return kept

    @overload
    def predict(
        self,
        image_bgr: np.ndarray,
        conf_thresh: float = 0.15,
        iou_thresh: float = 0.55,
        auto_mode: bool = False,
        return_diagnostics: Literal[False] = False,
    ) -> Tuple[List[Dict[str, Any]], float]: ...

    @overload
    def predict(
        self,
        image_bgr: np.ndarray,
        conf_thresh: float = 0.15,
        iou_thresh: float = 0.55,
        auto_mode: bool = False,
        *,
        return_diagnostics: Literal[True],
    ) -> Tuple[List[Dict[str, Any]], float, Dict[str, Any]]: ...

    def predict(
        self,
        image_bgr: np.ndarray,
        conf_thresh: float = 0.15,
        iou_thresh: float = 0.55,
        auto_mode: bool = False,
        return_diagnostics: bool = False,
    ) -> Union[Tuple[List[Dict[str, Any]], float], Tuple[List[Dict[str, Any]], float, Dict[str, Any]]]:
        """
        Runs direct single-pass YOLOv8 object detection on a BGR image array.

        Args:
            image_bgr: Input image in BGR format.
            conf_thresh: Confidence threshold for detections.
            iou_thresh: NMS IoU overlap threshold.
            auto_mode: Retained for API compatibility; fallback is disabled so
                inference always runs as a direct single pass at conf_thresh.
            return_diagnostics: Whether to include inference diagnostics metadata.

        Returns:
            Tuple of (raw_detections_list, inference_duration_ms) or
            Tuple of (raw_detections_list, inference_duration_ms, diagnostics_dict) if return_diagnostics=True.
        """
        start_time = time.perf_counter()
        orig_h, orig_w = image_bgr.shape[:2]

        if (
            orig_h <= 0
            or orig_w <= 0
            or orig_h > settings.MAX_IMAGE_DIMENSION
            or orig_w > settings.MAX_IMAGE_DIMENSION
            or (orig_h * orig_w) > settings.MAX_IMAGE_PIXELS
        ):
            raise ValueError(
                f"Image dimensions ({orig_w}x{orig_h}) exceed maximum allowed limits "
                f"({settings.MAX_IMAGE_DIMENSION}px max edge, {settings.MAX_IMAGE_PIXELS}px max area)."
            )

        scale = 1.0
        strategy = "direct"
        effective_thresh = conf_thresh

        # Direct single-pass inference matching training/evaluation protocol (no fallback).
        work_img = image_bgr

        results = self.model.predict(
            work_img,
            conf=conf_thresh,
            iou=iou_thresh,
            imgsz=640,
            device=self.device,
            verbose=False,
        )

        raw_detections = self._extract_detections(results, scale)

        duration_ms = (time.perf_counter() - start_time) * 1000.0

        if return_diagnostics:
            diagnostics = {
                "auto_mode": False,
                "strategy": strategy,
                "scale_factor": round(float(scale), 3),
                "is_auto_adapted": False,
                "effective_conf_thresh": round(float(effective_thresh), 4),
                "original_dimensions": [orig_w, orig_h],
            }
            return raw_detections, round(duration_ms, 2), diagnostics

        return raw_detections, round(duration_ms, 2)

