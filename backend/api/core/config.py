#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Application Settings & Environment Configuration
================================================
Defines dynamic paths, model checkpoints, and runtime hyperparameters.
No hardcoded absolute paths: everything resolves relative to project root.
"""

import os
import sys
from pathlib import Path
from typing import List

# Dynamic project root & backend dir resolution
PROJECT_ROOT = Path(__file__).resolve().parents[3]
BACKEND_DIR = Path(__file__).resolve().parents[2]

# Ensure project root and backend dir are in sys.path
for path_to_add in (str(PROJECT_ROOT), str(BACKEND_DIR)):
    if path_to_add not in sys.path:
        sys.path.insert(0, path_to_add)


def _resolve_asset_path(*relative_parts: str) -> Path:
    """Helper to resolve asset from backend/ first, then PROJECT_ROOT."""
    candidate = BACKEND_DIR.joinpath(*relative_parts)
    if candidate.exists():
        return candidate
    return PROJECT_ROOT.joinpath(*relative_parts)


class Settings:
    """Central configuration for Sushi AI FastAPI backend."""

    # Project Root & Backend Dir
    PROJECT_ROOT: Path = PROJECT_ROOT
    BACKEND_DIR: Path = BACKEND_DIR

    # API Metadata
    API_TITLE: str = "Sushi AI Scientific Inference API"
    API_VERSION: str = "0.1.0"
    API_DESCRIPTION: str = (
        "REST API for multi-stage sushi object detection (YOLOv8n E2 Stage 2) "
        "and recipe-derived baseline calorie estimation (B0/B1/B2) using verified USDA FDC & MEXT references."
    )
    API_PREFIX: str = "/api/v1"

    # Environment
    ENV: str = os.getenv("SUSHI_ENV", "development")
    DEBUG: bool = os.getenv("SUSHI_DEBUG", "false").lower() in ("true", "1", "t")
    HOST: str = os.getenv("SUSHI_HOST", "0.0.0.0")
    PORT: int = int(os.getenv("SUSHI_PORT", "8008"))

    # CORS
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3001",
        "http://localhost:3333",
        "http://127.0.0.1:3333",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
        "http://localhost:8008",
        "http://127.0.0.1:8008",
    ]

    # File Upload Limits
    MAX_UPLOAD_SIZE_BYTES: int = 10 * 1024 * 1024  # 10 MB
    ALLOWED_IMAGE_TYPES: List[str] = ["image/jpeg", "image/png", "image/webp"]
    ALLOWED_IMAGE_EXTENSIONS: List[str] = [".jpg", ".jpeg", ".png", ".webp"]

    # Model & Schema Paths (Dynamically relative to BACKEND_DIR or PROJECT_ROOT)
    MODEL_PATH: Path = Path(os.getenv(
        "SUSHI_MODEL_PATH",
        str(_resolve_asset_path("runs", "sushi", "E2_stage2_private11", "weights", "best.pt")),
    ))
    SCHEMA_PATH: Path = Path(os.getenv(
        "SUSHI_SCHEMA_PATH",
        str(_resolve_asset_path("data", "schemas", "usda_verified_nutrition_reference.csv")),
    ))

    # Inference Default Parameters
    DEFAULT_CONF_THRESH: float = 0.25
    DEFAULT_IOU_THRESH: float = 0.50
    DEFAULT_CONTAINMENT_THRESH: float = 0.40
    DEFAULT_BASELINE_METHOD: str = "B2"


# Singleton instance
settings = Settings()

