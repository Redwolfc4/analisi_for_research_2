#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Application Settings & Environment Configuration
================================================
Defines dynamic paths, model checkpoints, and runtime hyperparameters.
No hardcoded absolute paths: everything resolves relative to project root.
"""

import hashlib
import json
import os
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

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
    HOST: str = os.getenv("SUSHI_HOST", "127.0.0.1")
    PORT: int = int(os.getenv("SUSHI_PORT", "8008"))

    # CORS
    _raw_cors_origins = os.getenv("SUSHI_CORS_ORIGINS", "").strip()
    CORS_ORIGINS: List[str] = (
        [origin.strip() for origin in _raw_cors_origins.split(",") if origin.strip()]
        if _raw_cors_origins
        else [
            "http://localhost:3000",
            "http://127.0.0.1:3000",
            "http://localhost:3001",
            "http://127.0.0.1:3001",
            "http://localhost:3002",
            "http://127.0.0.1:3002",
            "http://localhost:3333",
            "http://127.0.0.1:3333",
            "http://localhost:8000",
            "http://127.0.0.1:8000",
            "http://localhost:8008",
            "http://127.0.0.1:8008",
        ]
    )
    CORS_ALLOW_CREDENTIALS: bool = os.getenv("SUSHI_CORS_ALLOW_CREDENTIALS", "false").lower() in ("true", "1", "t")
    CORS_ALLOW_HEADERS: List[str] = ["Content-Type", "Authorization", "X-API-Key"]

    # File Upload & Image Safety Limits
    MAX_UPLOAD_SIZE_BYTES: int = 10 * 1024 * 1024  # 10 MB
    MAX_IMAGE_DIMENSION: int = int(os.getenv("SUSHI_MAX_IMAGE_DIMENSION", "8192"))
    MAX_IMAGE_PIXELS: int = int(os.getenv("SUSHI_MAX_IMAGE_PIXELS", "25000000"))
    ALLOWED_IMAGE_TYPES: List[str] = ["image/jpeg", "image/png", "image/webp"]
    ALLOWED_IMAGE_EXTENSIONS: List[str] = [".jpg", ".jpeg", ".png", ".webp"]

    # Concurrency, Rate Limiting & Optional API Key Security
    INFERENCE_MAX_CONCURRENCY: int = max(1, int(os.getenv("SUSHI_INFERENCE_MAX_CONCURRENCY", "2")))
    RATE_LIMIT_ENABLED: bool = os.getenv("SUSHI_RATE_LIMIT_ENABLED", "true").lower() in ("true", "1", "t")
    RATE_LIMIT_REQUESTS: int = max(1, int(os.getenv("SUSHI_RATE_LIMIT_REQUESTS", "30")))
    RATE_LIMIT_WINDOW_SECONDS: int = max(1, int(os.getenv("SUSHI_RATE_LIMIT_WINDOW_SECONDS", "60")))
    API_KEY: Optional[str] = os.getenv("SUSHI_API_KEY") or None

    # Scientific Model Lock Configuration (Phase 1.1)
    MODEL_LOCK_MODE: str = os.getenv("SUSHI_MODEL_LOCK_MODE", "strict").strip().lower()
    ACTIVE_MODEL_ID: str = os.getenv("SUSHI_ACTIVE_MODEL_ID", "E11_B_hard_negative_200").strip()
    MODEL_REGISTRY_PATH: Path = BACKEND_DIR / "api" / "core" / "model_registry.json"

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
        MODEL_PATH: Path = _resolve_asset_path("runs", "sushi", ACTIVE_MODEL_ID, "weights", "best.pt")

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
    MODEL_NAME: str = os.getenv("SUSHI_MODEL_NAME", "YOLOv8n E11-B Unified 21-Class (Hard Negative Remediation)")
    MODEL_ARCHITECTURE: str = os.getenv("SUSHI_MODEL_ARCHITECTURE", "YOLOv8n")
    MODEL_TASK: str = os.getenv("SUSHI_MODEL_TASK", "Unified 21-Class Sushi Object Detection")
    MODEL_EPOCHS: int = int(os.getenv("SUSHI_MODEL_EPOCHS", "20"))

    @property
    def CHECKPOINT_RELATIVE_PATH(self) -> str:
        """Returns relative path from PROJECT_ROOT or fallback to string."""
        try:
            return str(self.MODEL_PATH.relative_to(self.PROJECT_ROOT))
        except ValueError:
            return str(self.MODEL_PATH)

    def load_model_registry(self) -> Dict[str, Any]:
        """Loads the structured model registry JSON."""
        if not self.MODEL_REGISTRY_PATH.exists():
            return {"models": {}}
        return json.loads(self.MODEL_REGISTRY_PATH.read_text(encoding="utf-8"))

    @staticmethod
    def compute_sha256(file_path: Path) -> str:
        """Computes SHA-256 hex digest for a file."""
        h = hashlib.sha256()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(1024 * 1024), b""):
                h.update(chunk)
        return h.hexdigest()

    def validate_model_lock(self, model_path_override: Optional[Path] = None, active_id_override: Optional[str] = None) -> Dict[str, Any]:
        """
        Validates checkpoint existence, SHA-256 integrity, registry membership,
        and nutrition schema availability when MODEL_LOCK_MODE == 'strict'.
        Raises RuntimeError on any mismatch (no silent fallback).
        """
        target_path = model_path_override or self.MODEL_PATH
        target_id = active_id_override or self.ACTIVE_MODEL_ID
        registry = self.load_model_registry().get("models", {})

        if self.ENV != "development" and self.MODEL_LOCK_MODE != "strict":
            raise RuntimeError(
                "STRICT_LOCK_ERROR: SUSHI_MODEL_LOCK_MODE must be 'strict' in non-development environments."
            )

        if self.MODEL_LOCK_MODE == "strict":
            if target_id not in registry:
                raise RuntimeError(f"STRICT_LOCK_ERROR: Unsupported SUSHI_ACTIVE_MODEL_ID '{target_id}'.")
            if not target_path.exists():
                raise RuntimeError(f"STRICT_LOCK_ERROR: Locked checkpoint missing at '{target_path}'.")
            expected_sha = registry[target_id].get("checkpoint_sha256")
            actual_sha = self.compute_sha256(target_path)
            if expected_sha and actual_sha != expected_sha:
                raise RuntimeError(
                    f"STRICT_LOCK_ERROR: Checksum mismatch for '{target_id}'. "
                    f"Expected {expected_sha[:12]}..., got {actual_sha[:12]}..."
                )
            if not self.SCHEMA_PATH.exists():
                raise RuntimeError(f"STRICT_LOCK_ERROR: Nutrition schema missing at '{self.SCHEMA_PATH}'.")

        return {
            "lock_mode": self.MODEL_LOCK_MODE,
            "active_model_id": target_id,
            "checkpoint_path": str(target_path),
            "verified": True,
        }

    # Inference Default Parameters
    DEFAULT_CONF_THRESH: float = 0.30
    DEFAULT_IOU_THRESH: float = 0.55
    DEFAULT_CONTAINMENT_THRESH: float = 0.40
    DEFAULT_BASELINE_METHOD: str = "B2"


# Singleton instance
settings = Settings()

