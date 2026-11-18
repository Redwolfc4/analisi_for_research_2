"""
Sushi AI: Image-Based Sushi Calorie Estimation & Two-Stage Object Detection
Package architecture designed for modularity, clean code, and reproducibility.
"""

__version__ = "1.1.0"
__author__ = "Rinna-chan & Research Team"

from sushi_ai.core.config import load_config
from sushi_ai.core.runtime import verify_runtime_environment

__all__ = [
    "__version__",
    "__author__",
    "load_config",
    "verify_runtime_environment",
]

