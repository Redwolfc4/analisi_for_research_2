#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sushi Image Inference Router
============================
Handles image upload, format validation, YOLO detection, and baseline calorie estimation.
"""

from pathlib import Path
import cv2
import numpy as np
from fastapi import APIRouter, File, Form, HTTPException, UploadFile, status
from fastapi.concurrency import run_in_threadpool

from backend.api.core.config import settings
from backend.api.schemas.common import BaselineMethodEnum, ExecutionStatusEnum
from backend.api.schemas.inference import (
    ImageMetadataResponse,
    InferenceAnalyzeResponse,
    InferenceParametersResponse,
)
from backend.machine_learning.calorie_service import CalorieEstimationService
from backend.machine_learning.yolo_service import YoloInferenceService

router = APIRouter(tags=["Inference"])


@router.post("/inference/analyze", response_model=InferenceAnalyzeResponse)
async def analyze_sushi_image(
    image: UploadFile = File(..., description="Sushi plate image file (JPG, PNG, WebP, max 10MB)"),
    conf_thresh: float = Form(
        default=settings.DEFAULT_CONF_THRESH,
        ge=0.01,
        le=0.99,
        description="YOLO confidence detection threshold (0.01 - 0.99)",
    ),
    iou_thresh: float = Form(
        default=settings.DEFAULT_IOU_THRESH,
        ge=0.05,
        le=0.95,
        description="NMS IoU overlap threshold (0.05 - 0.95)",
    ),
    containment_thresh: float = Form(
        default=settings.DEFAULT_CONTAINMENT_THRESH,
        ge=0.05,
        le=0.95,
        description="Hierarchical containment threshold for gunkan_nori (0.05 - 0.95)",
    ),
    baseline_method: BaselineMethodEnum = Form(
        default=BaselineMethodEnum.B2,
        description="Baseline calorie estimation formulation (B0, B1, or B2)",
    ),
    auto_mode: bool = Form(
        default=True,
        description="Whether Autonomous Adaptive AI Mode is enabled for zero-effort calibration",
    ),
):
    """
    Executes end-to-end sushi analysis:
    1. Validates and decodes uploaded image.
    2. Runs Autonomous Adaptive YOLOv8 object detection.
    3. Executes hierarchical suppression and anti-double counting.
    4. Calculates recipe-derived baseline calories (B0, B1, B2).
    5. Returns structured detections, component deconstruction, and provenance metadata.
    """
    # 1. Validate file extension and MIME type
    filename = image.filename or "unknown_upload.jpg"
    ext = Path(filename).suffix.lower()

    if ext not in settings.ALLOWED_IMAGE_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                f"Unsupported image extension '{ext}'. "
                f"Allowed extensions are: {', '.join(settings.ALLOWED_IMAGE_EXTENSIONS)}"
            ),
        )

    # 2. Read file contents and check size limit
    contents = await image.read()
    if len(contents) > settings.MAX_UPLOAD_SIZE_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            detail=f"File size exceeds maximum allowed limit of {settings.MAX_UPLOAD_SIZE_BYTES // (1024 * 1024)} MB.",
        )

    # 3. Decode image with OpenCV
    nparr = np.frombuffer(contents, np.uint8)
    img_bgr = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    if img_bgr is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Failed to decode image file. The image data is corrupted or unreadable.",
        )

    height, width, channels = img_bgr.shape

    # 4. Run Autonomous YOLO object detection via singleton service in worker threadpool (non-blocking)
    yolo_service = YoloInferenceService.get_instance()
    raw_detections, inference_duration_ms, diagnostics = await run_in_threadpool(
        lambda: yolo_service.predict(
            image_bgr=img_bgr,
            conf_thresh=conf_thresh,
            iou_thresh=iou_thresh,
            auto_mode=auto_mode,
            return_diagnostics=True,
        )
    )

    # 5. Process plate through Calorie Engine in worker threadpool (non-blocking)
    calorie_service = CalorieEstimationService.get_instance()
    plate_results = await run_in_threadpool(
        calorie_service.process_plate,
        raw_detections=raw_detections,
        method=baseline_method.value,
        iou_thresh=iou_thresh,
        containment_thresh=containment_thresh,
    )

    # 6. Assemble complete response payload
    exec_status = (
        ExecutionStatusEnum.SUCCESS
        if plate_results["summary"].execution_status == "SUCCESS"
        else ExecutionStatusEnum.WARNING
    )

    return InferenceAnalyzeResponse(
        status=exec_status,
        image_metadata=ImageMetadataResponse(
            filename=filename,
            width=width,
            height=height,
            channels=channels,
            inference_time_ms=inference_duration_ms,
            scale_factor=diagnostics.get("scale_factor", 1.0),
            is_auto_adapted=diagnostics.get("is_auto_adapted", False),
        ),
        parameters=InferenceParametersResponse(
            model_id=settings.ACTIVE_MODEL_ID,
            model_name=settings.MODEL_NAME,
            model_architecture=settings.MODEL_ARCHITECTURE,
            model_checkpoint=settings.CHECKPOINT_RELATIVE_PATH,
            checkpoint_sha256=yolo_service.checkpoint_sha256,
            schema_path=str(settings.SCHEMA_PATH.relative_to(settings.PROJECT_ROOT)) if settings.SCHEMA_PATH.is_relative_to(settings.PROJECT_ROOT) else str(settings.SCHEMA_PATH),
            baseline_method=baseline_method,
            conf_thresh=round(conf_thresh, 4),
            iou_thresh=round(iou_thresh, 4),
            containment_thresh=round(containment_thresh, 4),
            auto_mode=auto_mode,
            adaptation_strategy=diagnostics.get("strategy", "direct"),
            effective_conf_thresh=diagnostics.get("effective_conf_thresh", conf_thresh),
        ),
        summary=plate_results["summary"],
        baseline_comparison=plate_results["baseline_comparison"],
        category_summary=plate_results.get("category_summary", []),
        detections=plate_results["detections"],
        warnings=plate_results["warnings"],
    )

