#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Error Handlers & Standardized HTTP Error Responses
==================================================
Ensures consistent, type-safe, and informative JSON error payloads.
"""

import logging
from typing import Any, Dict, Optional
from fastapi import FastAPI, HTTPException, Request, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from backend.api.core.config import settings

logger = logging.getLogger("sushi_ai_api")


class ErrorDetail(BaseModel):
    """Standardized error payload schema."""

    code: str
    message: str
    details: Optional[Dict[str, Any]] = None


class ErrorResponse(BaseModel):
    """Outer error response container."""

    status: str = "ERROR"
    error: ErrorDetail


def setup_exception_handlers(app: FastAPI) -> None:
    """Registers global exception handlers on the FastAPI application."""

    @app.exception_handler(HTTPException)
    async def http_exception_handler(request: Request, exc: HTTPException):
        code_str = f"HTTP_{exc.status_code}"
        if exc.status_code == status.HTTP_400_BAD_REQUEST:
            code_str = "BAD_REQUEST"
        elif exc.status_code == status.HTTP_401_UNAUTHORIZED:
            code_str = "UNAUTHORIZED"
        elif exc.status_code == status.HTTP_404_NOT_FOUND:
            code_str = "RESOURCE_NOT_FOUND"
        elif exc.status_code == status.HTTP_413_CONTENT_TOO_LARGE:
            code_str = "PAYLOAD_TOO_LARGE"
        elif exc.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT:
            code_str = "VALIDATION_OR_DECODE_ERROR"
        elif exc.status_code == status.HTTP_429_TOO_MANY_REQUESTS:
            code_str = "RATE_LIMIT_EXCEEDED"

        return JSONResponse(
            status_code=exc.status_code,
            headers=exc.headers,
            content={
                "status": "ERROR",
                "error": {
                    "code": code_str,
                    "message": str(exc.detail),
                    "details": None,
                },
            },
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception):
        logger.exception("Unhandled exception on %s %s", request.url.path, request.method)
        details = {"type": exc.__class__.__name__, "info": str(exc)} if settings.DEBUG else None
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "status": "ERROR",
                "error": {
                    "code": "INTERNAL_SERVER_ERROR",
                    "message": "An unexpected error occurred during processing.",
                    "details": details,
                },
            },
        )

