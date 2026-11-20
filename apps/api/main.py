#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Compatibility entrypoint forwarding to backend.api.main
"""
from backend.api.main import app, lifespan, create_app

if __name__ == "__main__":
    import uvicorn
    from backend.api.core.config import settings
    uvicorn.run(
        "backend.api.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
    )
