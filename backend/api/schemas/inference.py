#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Inference Request & Response Schemas
====================================
Conforms strictly to Section D/E Tahap 5E-5F standards with Three-Dimensional Status Tracking.
"""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

from backend.api.schemas.common import (
    BaselineMethodEnum,
    EmpiricalValidationStatusEnum,
    EstimateTypeEnum,
    ExecutionStatusEnum,
)


class ComponentBreakdown(BaseModel):
    """Component-level deconstruction (Formula B2)."""

    shari_weight_g: float
    shari_kcal: float
    shari_ref_id: Optional[str] = Field(default="USDA FDC 168930", description="Nutritional database item reference")
    shari_energy_density_kcal_100g: Optional[float] = Field(default=130.0, description="Reference energy density per 100g")

    topping_weight_g: float
    topping_name: str
    topping_kcal: float
    topping_ref_id: Optional[str] = Field(default=None, description="Nutritional database item reference for topping")
    topping_energy_density_kcal_100g: Optional[float] = Field(default=None, description="Reference energy density per 100g")

    nori_weight_g: float
    nori_kcal: float
    nori_ref_id: Optional[str] = Field(default=None, description="Nutritional database item reference for nori")
    nori_energy_density_kcal_100g: Optional[float] = Field(default=None, description="Reference energy density per 100g")

    sauce_weight_g: float
    sauce_kcal: float
    sauce_ref_id: Optional[str] = Field(default=None, description="Nutritional database item reference for sauce")
    sauce_energy_density_kcal_100g: Optional[float] = Field(default=None, description="Reference energy density per 100g")


class DishDetectionItem(BaseModel):
    """Schema for a single detected sushi piece."""

    detection_id: int
    detected_class: str
    class_id: int
    detection_confidence: float
    bbox: List[float] = Field(..., description="[x1, y1, x2, y2] bounding box on original image")
    estimated_quantity: int = 1
    reference_weight_g: float
    actual_weight_g: Optional[float] = Field(
        default=None,
        description="Empirical laboratory weight in grams. Always null until physical weigh-in occurs."
    )
    estimated_kcal: Optional[float] = None
    contribution_to_total_kcal: float
    excluded_from_total: bool = False
    suppression_reason: Optional[str] = None
    components_breakdown: Optional[ComponentBreakdown] = None
    nutrition_provenance: str
    weight_provenance: str
    validity_status: str
    energy_scope: str = Field(
        default="COMPLETE_RECIPE",
        description="COMPLETE_RECIPE, or BASE_WITHOUT_TOPPING when the topping energy is not included",
    )


class PlateSummaryResponse(BaseModel):
    """Consolidated summary for the entire plate."""

    total_pieces_detected: int
    total_estimated_weight_g: float
    total_estimated_kcal: Optional[float] = None
    baseline_method: BaselineMethodEnum
    execution_status: ExecutionStatusEnum
    estimate_type: EstimateTypeEnum
    empirical_validation_status: EmpiricalValidationStatusEnum
    has_unverified_assumptions: bool
    has_missing_references: bool
    ground_truth_status: str = "proxy_baseline_heuristic_not_ground_truth"


class BaselineComparisonResponse(BaseModel):
    """Comparison across Baselines B0, B1, and B2."""

    b0_direct_total_kcal: Optional[float] = None
    b0_coverage_pieces: str
    b0_status: str
    b1_composite_total_kcal: Optional[float] = None
    b1_status: str
    b2_deconstructed_total_kcal: Optional[float] = None
    b2_status: str


class ImageMetadataResponse(BaseModel):
    """Metadata regarding the input image and inference execution."""

    filename: str
    width: int
    height: int
    channels: int
    inference_time_ms: float
    scale_factor: float = Field(default=1.0, description="Autonomous scaling ratio applied during preprocessing")
    is_auto_adapted: bool = Field(default=False, description="Whether autonomous adaptive processing was triggered")


class InferenceParametersResponse(BaseModel):
    """Echoed runtime inference parameters."""

    model_id: Optional[str] = Field(default=None, description="Verified active model ID from registry")
    model_name: Optional[str] = Field(default=None, description="Verified active model display name")
    model_architecture: Optional[str] = Field(default=None, description="Model architecture identifier")
    model_checkpoint: str
    checkpoint_sha256: Optional[str] = Field(default=None, description="SHA-256 hex digest of loaded checkpoint weights")
    schema_path: Optional[str] = Field(default=None, description="Active nutrition reference schema path")
    baseline_method: BaselineMethodEnum
    conf_thresh: float
    iou_thresh: float
    containment_thresh: float
    auto_mode: bool = Field(default=True, description="Whether Autonomous AI Mode is enabled")
    adaptation_strategy: str = Field(default="direct", description="Autonomous calibration strategy applied")
    effective_conf_thresh: Optional[float] = Field(default=None, description="Actual confidence threshold utilized")


class CategorySummaryItem(BaseModel):
    """Per-category aggregated quantity, weight, and calorie summary."""

    detected_class: str
    class_id: int
    quantity: int
    unit_weight_g: float
    total_weight_g: float
    unit_kcal: Optional[float] = None
    total_kcal: Optional[float] = None
    avg_confidence: float
    energy_scope: str = "COMPLETE_RECIPE"


class InferenceAnalyzeResponse(BaseModel):
    """Complete root response for POST /api/v1/inference/analyze."""

    status: ExecutionStatusEnum
    image_metadata: ImageMetadataResponse
    parameters: InferenceParametersResponse
    summary: PlateSummaryResponse
    baseline_comparison: BaselineComparisonResponse
    category_summary: List[CategorySummaryItem] = Field(
        default_factory=list,
        description="Per-category aggregated quantity, weight, and calorie totals",
    )
    detections: List[DishDetectionItem]
    warnings: List[str] = []

