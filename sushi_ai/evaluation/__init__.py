"""
Sushi AI Evaluation Package: Geometry, Nutrition Estimation, Recipe Compatibility, and E4 Fusion.
"""

from sushi_ai.evaluation.geometry import calculate_containment_ratio, calculate_standard_iou
from sushi_ai.evaluation.nutrition import estimate_portion_and_calories, load_nutrition_schema
from sushi_ai.evaluation.recipe import RECIPE_COMPATIBILITY_MAP, is_ingredient_compatible_with_dish
from sushi_ai.evaluation.fusion import run_e4_dual_fusion_inference
from sushi_ai.evaluation.benchmark import run_evaluation_cli

__all__ = [
    "calculate_standard_iou",
    "calculate_containment_ratio",
    "estimate_portion_and_calories",
    "load_nutrition_schema",
    "RECIPE_COMPATIBILITY_MAP",
    "is_ingredient_compatible_with_dish",
    "run_e4_dual_fusion_inference",
    "run_evaluation_cli",
]

