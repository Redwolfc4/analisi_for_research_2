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
from typing import Any, Dict, List, Literal, Optional, Tuple, Union, overload
import cv2
import numpy as np
import torch
from ultralytics import YOLO

from backend.api.core.config import settings
from sushi_ai.core.class_mapping import load_canonical_private11_mapping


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
            orig_bbox = [round(float(coord) / scale, 2) for coord in xyxy]
            detections.append({
                "bbox": orig_bbox,
                "class_id": cls_idx,
                "class_name": cls_name,
                "confidence": round(conf, 4),
            })
        return detections

    @overload
    def predict(
        self,
        image_bgr: np.ndarray,
        conf_thresh: float = 0.15,
        iou_thresh: float = 0.55,
        auto_mode: bool = True,
        return_diagnostics: Literal[False] = False,
    ) -> Tuple[List[Dict[str, Any]], float]: ...

    @overload
    def predict(
        self,
        image_bgr: np.ndarray,
        conf_thresh: float = 0.15,
        iou_thresh: float = 0.55,
        auto_mode: bool = True,
        *,
        return_diagnostics: Literal[True],
    ) -> Tuple[List[Dict[str, Any]], float, Dict[str, Any]]: ...

    def predict(
        self,
        image_bgr: np.ndarray,
        conf_thresh: float = 0.15,
        iou_thresh: float = 0.55,
        auto_mode: bool = True,
        return_diagnostics: bool = False,
    ) -> Union[Tuple[List[Dict[str, Any]], float], Tuple[List[Dict[str, Any]], float, Dict[str, Any]]]:
        """
        Runs object detection on a BGR image array with Autonomous Adaptive Calibration.

        Autonomous Pipeline:
        1. Analyzes input resolution. If min(H, W) < 480 px, autonomously applies high-fidelity
           Lanczos-4 upscaling to 640px to restore the receptive field of YOLOv8 P3 head.
        2. Tier 1 Pass: Runs detection at standard threshold.
        3. Tier 2 Fallback: If 0 detections and auto_mode is active, triggers adaptive sensitivity
           with Test-Time Augmentation (TTA) and/or multi-scale sliding tiles with NMS fusion.
        4. Bounding boxes are seamlessly projected back to the original input coordinate space.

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

        # --- Layer 1: Autonomous Resolution Scaling ---
        if auto_mode and min(orig_h, orig_w) < 480:
            scale = 640.0 / float(min(orig_h, orig_w))
            target_w = int(round(orig_w * scale))
            target_h = int(round(orig_h * scale))
            work_img = cv2.resize(image_bgr, (target_w, target_h), interpolation=cv2.INTER_LANCZOS4)
            strategy = "auto_scale_lanczos"
        else:
            work_img = image_bgr

        # --- Layer 2: Tier 1 Detection Pass ---
        results = self.model.predict(
            work_img,
            conf=conf_thresh,
            iou=iou_thresh,
            imgsz=640,
            device=self.device,
            verbose=False,
        )

        raw_detections = self._extract_detections(results, scale)

        # --- Layer 3: Tier 2 Autonomous Adaptive Fallback ---
        if auto_mode and len(raw_detections) == 0:
            # Skenario 0 detections: coba adaptive sensitivity + TTA
            effective_thresh = max(0.06, round(conf_thresh * 0.5, 3))
            res_tta = self.model.predict(
                work_img,
                conf=effective_thresh,
                imgsz=640,
                augment=True,
                device=self.device,
                verbose=False,
            )

            tta_detections = self._extract_detections(res_tta, scale)
            if tta_detections:
                strategy = "auto_scale_tta" if scale > 1.0 else "adaptive_sensitivity_tta"
                raw_detections.extend(tta_detections)
            else:
                # Tiled Slicing Pass untuk piring sushi padat berukuran kecil
                sh, sw = work_img.shape[:2]
                slice_w, slice_h = int(sw * 0.6), int(sh * 0.6)
                candidate_boxes: List[List[float]] = []
                candidate_scores: List[float] = []
                candidate_classes: List[int] = []

                for y in [0, sh - slice_h]:
                    for x in [0, sw - slice_w]:
                        patch = work_img[y:y+slice_h, x:x+slice_w]
                        r_list = self.model.predict(
                            patch,
                            conf=effective_thresh,
                            imgsz=640,
                            device=self.device,
                            verbose=False,
                        )
                        r_patch = next(iter(r_list), None) if r_list else None
                        patch_boxes = getattr(r_patch, "boxes", None)
                        if patch_boxes is not None and len(patch_boxes) > 0:
                            for b in patch_boxes:
                                c_idx = int(b.cls[0].cpu().numpy())
                                c_conf = float(b.conf[0].cpu().numpy())
                                p_xyxy = b.xyxy[0].cpu().numpy().tolist()
                                # Map ke koordinat work_img, lalu ke original
                                gx1 = (p_xyxy[0] + x) / scale
                                gy1 = (p_xyxy[1] + y) / scale
                                gx2 = (p_xyxy[2] + x) / scale
                                gy2 = (p_xyxy[3] + y) / scale
                                candidate_boxes.append([gx1, gy1, gx2 - gx1, gy2 - gy1])
                                candidate_scores.append(c_conf)
                                candidate_classes.append(c_idx)

                if candidate_boxes:
                    indices = cv2.dnn.NMSBoxes(
                        candidate_boxes,
                        candidate_scores,
                        score_threshold=effective_thresh,
                        nms_threshold=0.45,
                    )
                    if len(indices) > 0:
                        strategy = "tiled_multi_scale"
                        for idx in np.array(indices).flatten():
                            c_box = candidate_boxes[idx]
                            c_id = candidate_classes[idx]
                            raw_detections.append({
                                "bbox": [
                                    round(c_box[0], 2),
                                    round(c_box[1], 2),
                                    round(c_box[0] + c_box[2], 2),
                                    round(c_box[1] + c_box[3], 2),
                                ],
                                "class_id": c_id,
                                "class_name": self._resolve_class_name(c_id),
                                "confidence": round(candidate_scores[idx], 4),
                            })

        duration_ms = (time.perf_counter() - start_time) * 1000.0

        if return_diagnostics:
            diagnostics = {
                "auto_mode": auto_mode,
                "strategy": strategy,
                "scale_factor": round(float(scale), 3),
                "is_auto_adapted": scale > 1.0 or strategy != "direct",
                "effective_conf_thresh": round(float(effective_thresh), 4),
                "original_dimensions": [orig_w, orig_h],
            }
            return raw_detections, round(duration_ms, 2), diagnostics

        return raw_detections, round(duration_ms, 2)

