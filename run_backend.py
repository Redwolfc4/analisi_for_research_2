#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sushi AI Backend Runner Script
==============================
Direct launcher for the FastAPI server with dynamic path resolution.
Usage:
    python run_backend.py
    ./backend/Env/bin/python run_backend.py
"""

import os
import sys
from pathlib import Path

# Ensure workspace root is in sys.path and exported to PYTHONPATH for uvicorn reloader subprocesses
PROJECT_ROOT = Path(__file__).resolve().parent
str_root = str(PROJECT_ROOT)

if str_root not in sys.path:
    sys.path.insert(0, str_root)

cur_pp = os.environ.get("PYTHONPATH", "")
if str_root not in cur_pp.split(os.pathsep):
    os.environ["PYTHONPATH"] = f"{str_root}{os.pathsep}{cur_pp}" if cur_pp else str_root

import uvicorn
from backend.api.core.config import settings

if __name__ == "__main__":
    print(f"🚀 Menjalankan Sushi AI Backend di http://{settings.HOST}:{settings.PORT}")
    print(f"📖 Swagger API Docs: http://{settings.HOST}:{settings.PORT}/docs")
    uvicorn.run(
        "backend.api.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=True,
    )

