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
        model_name="YOLOv8n E2 Stage 2 (Fine-Tuned)",
        architecture="YOLOv8n",
        checkpoint_path=str(settings.MODEL_PATH.relative_to(settings.PROJECT_ROOT)),
        task="Hierarchical Sushi Object Detection",
        trained_epochs=58,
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
            "Model outputs are proxy recipe-derived baseline estimates (RECIPE_DERIVED_PROXY). "
            "Not validated against physical laboratory ground truth."
        ),
    )

