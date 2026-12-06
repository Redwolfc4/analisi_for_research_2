#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sushi AI FastAPI Application Entrypoint
=======================================
Modular entrypoint with lifespan singleton model initialization,
CORS security middleware, and standardized error handling.
"""

import os
import sys
from pathlib import Path

# Bootstrap project root to sys.path and PYTHONPATH so uvicorn reloader subprocesses inherit it
PROJECT_ROOT = Path(__file__).resolve().parents[2]
str_root = str(PROJECT_ROOT)
if str_root not in sys.path:
    sys.path.insert(0, str_root)

cur_pp = os.environ.get("PYTHONPATH", "")
if str_root not in cur_pp.split(os.pathsep):
    os.environ["PYTHONPATH"] = f"{str_root}{os.pathsep}{cur_pp}" if cur_pp else str_root

from contextlib import asynccontextmanager
import logging
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from backend.api.core.config import settings
from backend.api.core.errors import setup_exception_handlers
from backend.api.routers import health, inference, model
from backend.api.routers.model import _load_metrics_for_checkpoint, _resolve_active_classes
from backend.machine_learning.calorie_service import CalorieEstimationService
from backend.machine_learning.yolo_service import YoloInferenceService

# Setup logger
logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] [%(levelname)s] [%(name)s] %(message)s",
)
logger = logging.getLogger("sushi_ai_api")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    FastAPI Lifespan Context Manager.
    Enforces strict scientific model lock and pre-loads weights & nutrition schema.
    """
    logger.info("Initializing Sushi AI API services...")
    lock_info = settings.validate_model_lock()
    logger.info(f"Scientific Model Lock verified: {lock_info['active_model_id']} (mode={lock_info['lock_mode']})")
    logger.info(f"Loading YOLO Model from: {settings.MODEL_PATH}")
    yolo_svc = YoloInferenceService.get_instance(model_path=settings.MODEL_PATH)
    logger.info(f"YOLO Model loaded successfully on device: {yolo_svc.device}")

    logger.info(f"Loading Nutrition Database from: {settings.SCHEMA_PATH}")
    CalorieEstimationService.get_instance(schema_path=settings.SCHEMA_PATH)
    logger.info("Calorie Estimation Engine initialized successfully.")

    yield

    logger.info("Shutting down Sushi AI API services...")


def create_app() -> FastAPI:
    """Factory function for FastAPI application."""
    is_dev = settings.ENV == "development"
    app = FastAPI(
        title=settings.API_TITLE,
        version=settings.API_VERSION,
        description=settings.API_DESCRIPTION,
        lifespan=lifespan,
        docs_url="/docs" if is_dev else None,
        redoc_url="/redoc" if is_dev else None,
    )

    # Setup CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=settings.CORS_ALLOW_HEADERS,
    )

    # SaaS Timing, Platform, and Security Headers Middleware
    @app.middleware("http")
    async def add_process_time_and_saas_headers(request, call_next):
        import time
        start_time = time.perf_counter()
        response = await call_next(request)
        process_time_ms = (time.perf_counter() - start_time) * 1000.0
        response.headers["X-Process-Time"] = f"{process_time_ms:.2f}ms"
        response.headers["X-Platform"] = "SushiAI-SaaS-Vision"
        response.headers["X-API-Version"] = settings.API_VERSION
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["X-Permitted-Cross-Domain-Policies"] = "none"
        response.headers["Permissions-Policy"] = "microphone=(), geolocation=()"
        if request.url.path.startswith(settings.API_PREFIX):
            response.headers["Cache-Control"] = "no-store"
            response.headers["Content-Security-Policy"] = "default-src 'none'; frame-ancestors 'none'"
        if request.url.scheme == "https" or request.headers.get("x-forwarded-proto") == "https":
            response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        return response

    # Setup custom exception handlers
    setup_exception_handlers(app)

    # Register Routers under /api/v1
    app.include_router(health.router, prefix=settings.API_PREFIX)
    app.include_router(model.router, prefix=settings.API_PREFIX)
    app.include_router(inference.router, prefix=settings.API_PREFIX)

    # Setup template engine for Enterprise Developer Portal
    templates_dir = Path(__file__).resolve().parent / "templates"
    templates = Jinja2Templates(directory=str(templates_dir))

    # Mount static files for Developer Portal assets
    static_dir = Path(__file__).resolve().parent / "static"
    static_dir.mkdir(parents=True, exist_ok=True)
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

    @app.get("/", tags=["Root"])
    async def root_redirect(request: Request):
        """
        Serves the Enterprise API Landing Page & Developer Portal with Content Negotiation.
        - Returns interactive HTML portal for browsers (Accept: text/html).
        - Returns structured JSON for programmatic API clients (Accept: application/json or ?format=json).
        """
        accept_header = request.headers.get("accept", "")
        format_query = request.query_params.get("format", "").lower()

        # Content Negotiation: return JSON if explicitly requested or Accept header is purely JSON
        if format_query == "json" or ("application/json" in accept_header and "text/html" not in accept_header):
            return JSONResponse(
                content={
                    "name": settings.API_TITLE,
                    "version": settings.API_VERSION,
                    "docs_url": "/docs" if settings.ENV == "development" else None,
                    "endpoints": {
                        "health": f"{settings.API_PREFIX}/health",
                        "model_info": f"{settings.API_PREFIX}/model/info",
                        "inference_analyze": f"{settings.API_PREFIX}/inference/analyze",
                    },
                    "status": "ONLINE",
                }
            )

        # Retrieve computing device and active model metrics safely
        try:
            yolo_svc = YoloInferenceService.get_instance()
            device_str = yolo_svc.device if yolo_svc else "cuda:0"
        except Exception:
            device_str = "cuda:0"

        model_path_str = str(settings.MODEL_PATH)
        active_classes = _resolve_active_classes(model_path_str)
        active_metrics = _load_metrics_for_checkpoint(model_path_str)

        return templates.TemplateResponse(
            request=request,
            name="portal.html",
            context={
                "title": settings.API_TITLE,
                "api_version": settings.API_VERSION,
                "description": settings.API_DESCRIPTION,
                "api_prefix": settings.API_PREFIX,
                "port": settings.PORT,
                "device": device_str,
                "model_name": settings.MODEL_NAME,
                "trained_epochs": settings.MODEL_EPOCHS,
                "classes_count": len(active_classes),
                "map50_pct": f"{active_metrics.get('mAP50', 0.9194) * 100:.2f}%",
                "precision_pct": f"{active_metrics.get('precision', 0.9454) * 100:.2f}%",
                "recall_pct": f"{active_metrics.get('recall', 0.9149) * 100:.2f}%",
                "checkpoint_dir": settings.MODEL_PATH.parent.parent.name,
            },
        )

    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "backend.api.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
    )

