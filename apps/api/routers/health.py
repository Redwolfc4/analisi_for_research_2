#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Health & Liveness Check Router
==============================
"""

from datetime import datetime, timezone
import torch
from fastapi import APIRouter

from apps.api.core.config import settings
from apps.api.schemas.model_info import HealthResponse
from apps.api.services.yolo_service import YoloInferenceService

router = APIRouter(tags=["Health"])


@router.get("/health", response_model=HealthResponse)
async def check_health():
    """
    Returns service health, model residency, computing device, and current timestamp.
    """
    # Ensure YOLO model singleton is instantiated
    yolo_svc = YoloInferenceService.get_instance()
    yolo_loaded = yolo_svc.model is not None
    device_str = yolo_svc.device

    return HealthResponse(
        status="HEALTHY",
        engine_status="READY",
        model_loaded=yolo_loaded,
        device=device_str,
        timestamp=datetime.now(timezone.utc).isoformat(),
        api_version=settings.API_VERSION,
    )
