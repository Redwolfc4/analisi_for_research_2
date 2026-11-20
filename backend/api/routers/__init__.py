# -*- coding: utf-8 -*-
from backend.api.routers.health import router as health_router
from backend.api.routers.inference import router as inference_router
from backend.api.routers.model import router as model_router

__all__ = ["health_router", "inference_router", "model_router"]

