#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sushi AI FastAPI Application Entrypoint
=======================================
Modular entrypoint with lifespan singleton model initialization,
CORS security middleware, and standardized error handling.
"""

from contextlib import asynccontextmanager
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from backend.api.core.config import settings
from backend.api.core.errors import setup_exception_handlers
from backend.api.routers import health, inference, model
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
    Pre-loads YOLOv8n E2 weights and nutritional references once at startup.
    """
    logger.info("Initializing Sushi AI API services...")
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
    app = FastAPI(
        title=settings.API_TITLE,
        version=settings.API_VERSION,
        description=settings.API_DESCRIPTION,
        lifespan=lifespan,
        docs_url="/docs",
        redoc_url="/redoc",
    )

    # Setup CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["*"],
    )

    # Setup custom exception handlers
    setup_exception_handlers(app)

    # Register Routers under /api/v1
    app.include_router(health.router, prefix=settings.API_PREFIX)
    app.include_router(model.router, prefix=settings.API_PREFIX)
    app.include_router(inference.router, prefix=settings.API_PREFIX)

    @app.get("/", tags=["Root"])
    async def root_redirect():
        return JSONResponse(
            content={
                "name": settings.API_TITLE,
                "version": settings.API_VERSION,
                "docs_url": "/docs",
                "endpoints": {
                    "health": f"{settings.API_PREFIX}/health",
                    "model_info": f"{settings.API_PREFIX}/model/info",
                    "inference_analyze": f"{settings.API_PREFIX}/inference/analyze",
                },
                "status": "ONLINE",
            }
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

