#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sushi Image Inference Router
============================
Handles image upload, format validation, YOLO detection, and baseline calorie estimation.
"""

import asyncio
import hmac
import io
from pathlib import Path
import re
from typing import Optional
import cv2
import numpy as np
from fastapi import APIRouter, File, Form, Header, HTTPException, Request, UploadFile, status
from fastapi.concurrency import run_in_threadpool
from PIL import Image, UnidentifiedImageError

from backend.api.core.config import settings
from backend.api.core.rate_limit import SlidingWindowRateLimiter
from backend.api.schemas.common import BaselineMethodEnum, ExecutionStatusEnum
from backend.api.schemas.inference import (
    ImageMetadataResponse,
    InferenceAnalyzeResponse,
    InferenceParametersResponse,
)
from backend.machine_learning.calorie_service import CalorieEstimationService
from backend.machine_learning.yolo_service import YoloInferenceService

router = APIRouter(tags=["Inference"])
_inference_semaphore = asyncio.Semaphore(settings.INFERENCE_MAX_CONCURRENCY)
_rate_limiter = SlidingWindowRateLimiter()
_UPLOAD_CHUNK_SIZE = 1024 * 1024  # 1 MB


def _has_valid_image_magic_bytes(header: bytes) -> bool:
    """Validates image file signatures (JPEG, PNG, WebP) by magic bytes."""
    if header.startswith(b"\xff\xd8\xff"):
        return True
    if header.startswith(b"\x89PNG\r\n\x1a\n"):
        return True
    if len(header) >= 12 and header[:4] == b"RIFF" and header[8:12] == b"WEBP":
        return True
    return False


def _validate_image_dimensions_from_header(contents: bytes) -> None:
    """Inspects image dimensions from header before full decode to prevent decompression bombs."""
    try:
        with Image.open(io.BytesIO(contents)) as pil_img:
            width, height = pil_img.size
    except Image.DecompressionBombError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Image dimensions exceed safety limits (potential decompression bomb).",
        ) from exc
    except (UnidentifiedImageError, OSError) as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Failed to decode image file. The image data is corrupted or unreadable.",
        ) from exc

    if (
        width <= 0
        or height <= 0
        or width > settings.MAX_IMAGE_DIMENSION
        or height > settings.MAX_IMAGE_DIMENSION
        or (width * height) > settings.MAX_IMAGE_PIXELS
    ):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=(
                f"Image dimensions ({width}x{height}) exceed maximum allowed limits "
                f"({settings.MAX_IMAGE_DIMENSION}px max edge, {settings.MAX_IMAGE_PIXELS:,}px max area)."
            ),
        )


@router.post("/inference/analyze", response_model=InferenceAnalyzeResponse)
async def analyze_sushi_image(
    request: Request,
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
        default=False,
        description="Disabled by default: direct single-pass inference without adaptive fallback",
    ),
    x_api_key: Optional[str] = Header(default=None, alias="X-API-Key"),
):
    """
    Executes end-to-end sushi analysis:
    1. Validates API key (if configured), extension, chunked size, magic bytes, and dimensions.
    2. Runs Autonomous Adaptive YOLOv8 object detection under concurrency semaphore.
    3. Executes hierarchical suppression and anti-double counting.
    4. Calculates recipe-derived baseline calories (B0, B1, B2).
    5. Returns structured detections, component deconstruction, and provenance metadata.
    """
    if settings.API_KEY:
        if not x_api_key or not hmac.compare_digest(x_api_key, settings.API_KEY):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or missing API key.",
            )

    if settings.RATE_LIMIT_ENABLED:
        client_ip = request.client.host if request.client else "unknown"
        allowed, retry_after = _rate_limiter.check(
            key=client_ip,
            max_requests=settings.RATE_LIMIT_REQUESTS,
            window_seconds=settings.RATE_LIMIT_WINDOW_SECONDS,
        )
        if not allowed:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Rate limit exceeded. Please retry later.",
                headers={"Retry-After": str(retry_after)},
            )

    # 1. Validate file extension and sanitize filename against traversal & payload injection
    raw_filename = (image.filename or "unknown_upload.jpg").replace("\\", "/")
    base_name = Path(raw_filename).name or "unknown_upload.jpg"
    safe_filename = re.sub(r"[^A-Za-z0-9._-]", "_", base_name).lstrip(".") or "unknown_upload.jpg"
    ext = Path(safe_filename).suffix.lower()

    if ext not in settings.ALLOWED_IMAGE_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                f"Unsupported image extension '{ext}'. "
                f"Allowed extensions are: {', '.join(settings.ALLOWED_IMAGE_EXTENSIONS)}"
            ),
        )

    # 2. Read file contents in chunks and enforce size limit early
    chunks = []
    total_size = 0
    while chunk := await image.read(_UPLOAD_CHUNK_SIZE):
        total_size += len(chunk)
        if total_size > settings.MAX_UPLOAD_SIZE_BYTES:
            raise HTTPException(
                status_code=status.HTTP_413_CONTENT_TOO_LARGE,
                detail=f"File size exceeds maximum allowed limit of {settings.MAX_UPLOAD_SIZE_BYTES // (1024 * 1024)} MB.",
            )
        chunks.append(chunk)
    contents = b"".join(chunks)

    if not contents or not _has_valid_image_magic_bytes(contents[:16]):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Failed to decode image file. Invalid or unsupported image header.",
        )

    _validate_image_dimensions_from_header(contents)

    # 3. Decode image with OpenCV
    nparr = np.frombuffer(contents, np.uint8)
    img_bgr = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    if img_bgr is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Failed to decode image file. The image data is corrupted or unreadable.",
        )

    height, width, channels = img_bgr.shape

    # 4 & 5. Run Autonomous YOLO detection & Calorie Engine under concurrency semaphore
    async with _inference_semaphore:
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
            filename=safe_filename,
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

