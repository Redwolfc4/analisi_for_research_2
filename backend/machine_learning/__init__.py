# -*- coding: utf-8 -*-
"""
Sushi AI Machine Learning Subsystem
===================================
Contains:
- yolo_service: Singleton YoloInferenceService for YOLOv8n E2 inference.
- calorie_service: Singleton CalorieEstimationService for recipe deconstruction.
- Core and portion submodules integrated with sushi_ai.
"""

from backend.machine_learning.calorie_service import CalorieEstimationService
from backend.machine_learning.yolo_service import YoloInferenceService
from sushi_ai.portion.calorie import BaselineCalorieEstimator

__all__ = [
    "CalorieEstimationService",
    "YoloInferenceService",
    "BaselineCalorieEstimator",
]

