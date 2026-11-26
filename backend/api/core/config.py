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
    joined = Path(*relative_parts)
    if joined.is_absolute() or joined.exists():
        return joined
    candidate = BACKEND_DIR.joinpath(*relative_parts)
    if candidate.exists():
        return candidate
    return PROJECT_ROOT.joinpath(*relative_parts)


def _load_env_file(env_path: Path) -> None:
    """Load key-value pairs from a .env file into os.environ if not already set."""
    if not env_path.is_file():
        return
    try:
        with open(env_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                k = k.strip()
                v = v.strip().strip("\"'")
                if k:
                    os.environ.setdefault(k, v)
    except Exception:
        pass


# Load backend/.env first, then fallback to PROJECT_ROOT/.env
_load_env_file(BACKEND_DIR / ".env")
_load_env_file(PROJECT_ROOT / ".env")


class Settings:
    """Central configuration for Sushi AI FastAPI backend."""

    # Project Root & Backend Dir
    PROJECT_ROOT: Path = PROJECT_ROOT
    BACKEND_DIR: Path = BACKEND_DIR

    # API Metadata
    API_TITLE: str = "Sushi AI Vision Platform API"
    API_VERSION: str = "1.0.0"
    API_DESCRIPTION: str = (
        "Enterprise REST API for multi-stage sushi object detection (YOLOv8n) "
        "and recipe-derived nutritional intelligence using verified USDA FDC & MEXT Japan references."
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
    _raw_model_path = os.getenv("SUSHI_MODEL_PATH")
    if _raw_model_path:
        _p = Path(_raw_model_path)
        if not _p.is_absolute():
            if (BACKEND_DIR / _p).exists():
                _p = BACKEND_DIR / _p
            elif (PROJECT_ROOT / _p).exists():
                _p = PROJECT_ROOT / _p
        MODEL_PATH: Path = _p
    else:
        _e8_path = _resolve_asset_path("runs", "sushi", "E8_unified_21class_v7", "weights", "best.pt")
        _e7_path = _resolve_asset_path("runs", "sushi", "E7_unified_21class_v6", "weights", "best.pt")
        _e6_path = _resolve_asset_path("runs", "sushi", "E6_unified_21class_v5", "weights", "best.pt")
        _e5_path = _resolve_asset_path("runs", "sushi", "E5_unified_21class_v4", "weights", "best.pt")
        _e4_path = _resolve_asset_path("runs", "sushi", "E4_unified_20class_v3", "weights", "best.pt")
        if _e8_path.exists():
            MODEL_PATH: Path = _e8_path
        elif _e7_path.exists():
            MODEL_PATH: Path = _e7_path
        elif _e6_path.exists():
            MODEL_PATH: Path = _e6_path
        elif _e5_path.exists():
            MODEL_PATH: Path = _e5_path
        elif _e4_path.exists():
            MODEL_PATH: Path = _e4_path
        else:
            MODEL_PATH: Path = _resolve_asset_path("runs", "sushi", "E2_stage2_private11", "weights", "best.pt")

    _raw_schema_path = os.getenv("SUSHI_SCHEMA_PATH")
    if _raw_schema_path:
        _sp = Path(_raw_schema_path)
        if not _sp.is_absolute():
            if (BACKEND_DIR / _sp).exists():
                _sp = BACKEND_DIR / _sp
            elif (PROJECT_ROOT / _sp).exists():
                _sp = PROJECT_ROOT / _sp
        SCHEMA_PATH: Path = _sp
    else:
        _v4_schema = _resolve_asset_path("data", "schemas", "usda_verified_nutrition_reference_v4.csv")
        _v3_schema = _resolve_asset_path("data", "schemas", "usda_verified_nutrition_reference_v3.csv")
        if _v4_schema.exists():
            SCHEMA_PATH: Path = _v4_schema
        elif _v3_schema.exists():
            SCHEMA_PATH: Path = _v3_schema
        else:
            SCHEMA_PATH: Path = _resolve_asset_path("data", "schemas", "usda_verified_nutrition_reference.csv")

    # Model Metadata & Specification (Configurable via .env)
    MODEL_NAME: str = os.getenv("SUSHI_MODEL_NAME", "YOLOv8n E8 Unified 21-Class Physical Bounds")
    MODEL_ARCHITECTURE: str = os.getenv("SUSHI_MODEL_ARCHITECTURE", "YOLOv8n")
    MODEL_TASK: str = os.getenv("SUSHI_MODEL_TASK", "Unified 21-Class Sushi Object Detection")
    MODEL_EPOCHS: int = int(os.getenv("SUSHI_MODEL_EPOCHS", "15"))

    @property
    def CHECKPOINT_RELATIVE_PATH(self) -> str:
        """Returns relative path from PROJECT_ROOT or fallback to string."""
        try:
            return str(self.MODEL_PATH.relative_to(self.PROJECT_ROOT))
        except ValueError:
            return str(self.MODEL_PATH)

    # Inference Default Parameters
    DEFAULT_CONF_THRESH: float = 0.30
    DEFAULT_IOU_THRESH: float = 0.55
    DEFAULT_CONTAINMENT_THRESH: float = 0.40
    DEFAULT_BASELINE_METHOD: str = "B2"


# Singleton instance
settings = Settings()

