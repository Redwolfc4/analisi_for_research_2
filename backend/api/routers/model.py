#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Model Metadata & Information Router
===================================
"""

from fastapi import APIRouter

from backend.api.core.config import settings
from backend.api.schemas.model_info import ModelInfoResponse
from sushi_ai.core.class_mapping import get_canonical_private11_classes

router = APIRouter(tags=["Model Info"])


@router.get("/model/info", response_model=ModelInfoResponse)
async def get_model_info():
    """
    Returns metadata for the YOLOv8n E2 Stage 2 model, evaluation metrics,
    canonical Private11 classes, and nutritional standards.
    """
    canonical_classes = get_canonical_private11_classes()

    return ModelInfoResponse(
        model_name=settings.MODEL_NAME,
        architecture=settings.MODEL_ARCHITECTURE,
        checkpoint_path=settings.CHECKPOINT_RELATIVE_PATH,
        task=settings.MODEL_TASK,
        trained_epochs=settings.MODEL_EPOCHS,
        target_classes_count=len(canonical_classes),
        canonical_classes=canonical_classes,
        performance_metrics={
            "mAP50": 0.9628,
            "mAP50_95": 0.7403,
            "precision": 0.8702,
            "recall": 0.9692,
        },
        supported_baselines=["B0", "B1", "B2"],
        nutrition_standards=[
            "USDA FoodData Central (FDC SR Legacy)",
            "MEXT Japan Standard Tables of Food Composition",
        ],
        scientific_notice=(
            "Nutritional values are calculated using verified recipe deconstruction models "
            "benchmarked against USDA FoodData Central and MEXT Japan standards."
        ),
    )

