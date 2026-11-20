#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sushi AI Portion & Calorie Estimation Package
=============================================
Unified modular components for:
- ArUco metric scale calibration
- Crop photometric & texture feature extraction
- Dataset schema validation
- Leakage-free GroupKFold portion weight regression
- USDA FoodData Central calorie mapping
- Physical sample ingestion quality gates
"""

from sushi_ai.portion.schema import (
    REQUIRED_COLUMNS,
    VALID_VIEW_ANGLES,
    EXPECTED_CLASSES,
    FEATURE_COLS,
    METRIC_COLS,
    parse_float,
    parse_optional_float,
    validate_portion_dataset,
)
from sushi_ai.portion.aruco import (
    detect_aruco_scale,
    inspect_aruco_presence,
)
from sushi_ai.portion.features import (
    extract_crop_descriptors,
    extract_features_from_image,
    generate_synthetic_features,
)
from sushi_ai.portion.regression import (
    compute_portion_metrics,
    build_regression_pipeline,
    train_and_eval_methods,
)
from sushi_ai.portion.calorie import (
    USDA_KCAL_PER_100G,
    DEFAULT_KCAL_PER_100G,
    compute_calorie_predictions,
    BaselineCalorieEstimator,
)
from sushi_ai.portion.ingestion import (
    run_sample_ingestion_check,
)

__all__ = [
    "REQUIRED_COLUMNS",
    "VALID_VIEW_ANGLES",
    "EXPECTED_CLASSES",
    "FEATURE_COLS",
    "METRIC_COLS",
    "parse_float",
    "parse_optional_float",
    "validate_portion_dataset",
    "detect_aruco_scale",
    "inspect_aruco_presence",
    "extract_crop_descriptors",
    "extract_features_from_image",
    "generate_synthetic_features",
    "compute_portion_metrics",
    "build_regression_pipeline",
    "train_and_eval_methods",
    "USDA_KCAL_PER_100G",
    "DEFAULT_KCAL_PER_100G",
    "compute_calorie_predictions",
    "run_sample_ingestion_check",
]

