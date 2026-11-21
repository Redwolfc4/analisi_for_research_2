#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Model Info & Health Check Schemas
=================================
"""

from typing import Dict, List, Optional
from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    """Schema for GET /api/v1/health."""

    status: str = Field(default="HEALTHY", description="Service health state")
    engine_status: str = Field(default="READY", description="Inference engine readiness")
    model_loaded: bool = Field(..., description="Whether YOLO weights are resident in memory")
    device: str = Field(..., description="Computing device (cuda or cpu)")
    timestamp: str = Field(..., description="ISO 8601 current server timestamp")
    api_version: str = Field(..., description="API version string")


class CanonicalClassItem(BaseModel):
    """Metadata item for one canonical Private11 class."""

    class_id: int
    canonical_class: str
    total_weight_g: float
    b2_calculated_kcal: float
    b1_composite_density_kcal_100g: Optional[float] = None
    b0_direct_kcal: Optional[float] = None
    validity_status: str
    notes: Optional[str] = None


class ModelInfoResponse(BaseModel):
    """Schema for GET /api/v1/model/info."""

    model_name: str = "YOLOv8n E2 Stage 2 (Fine-Tuned)"
    architecture: str = "YOLOv8n"
    checkpoint_path: str
    task: str = "Hierarchical Sushi Object Detection"
    trained_epochs: int = 58
    target_classes_count: int = 11
    canonical_classes: List[str]
    performance_metrics: Dict[str, float] = Field(
        default={
            "mAP50": 0.9628,
            "mAP50_95": 0.7403,
            "precision": 0.8702,
            "recall": 0.9692,
        }
    )
    supported_baselines: List[str] = ["B0", "B1", "B2"]
    nutrition_standards: List[str] = [
        "USDA FoodData Central (FDC SR Legacy)",
        "MEXT Japan Standard Tables of Food Composition",
    ]
    scientific_notice: str = (
        "Nutritional values are calculated using verified recipe deconstruction models "
        "benchmarked against USDA FoodData Central and MEXT Japan standards."
    )

