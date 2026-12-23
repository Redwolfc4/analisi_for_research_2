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

    active_model_id: str = "E12_gunkan_unified"
    model_name: str = "YOLOv8n E12 (18 classes, single gunkan class)"
    architecture: str = "YOLOv8n"
    checkpoint_path: str
    checkpoint_sha256: str = ""
    task: str = "18-class sushi object detection"
    trained_epochs: int = 20
    target_classes_count: int = 18
    model_output_classes: int = 18
    evaluated_classes: int = 18
    unsupported_evaluation_classes: List[str] = []
    dataset_version: str = "sushi_v11_gunkan_unified"
    evaluation_split: str = "test_internal"
    evaluation_status: str = "VERIFIED"
    canonical_classes: List[str]
    performance_metrics: Dict[str, float] = Field(default_factory=dict)
    supported_baselines: List[str] = ["B1", "B2"]
    nutrition_standards: List[str] = [
        "Fukagawa et al., Am. J. Clin. Nutr. 115(3), 619-624, 2022 (USDA FoodData Central)",
        "Watanabe and Kawai, Food Chemistry 238, 16-21, 2018 (Standard Tables of Food Composition in Japan)",
    ]
    known_scientific_limitations: List[str] = Field(default_factory=list)
    scientific_notice: str = (
        "Energy is a recipe-based estimate from reference masses, not a measurement. "
        "Gunkan energy covers the rice and nori base only; the topping is not included."
    )

