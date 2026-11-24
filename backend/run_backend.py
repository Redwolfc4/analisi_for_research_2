#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sushi AI Backend Runner Script (Local Directory Launcher)
=========================================================
Direct launcher for the FastAPI server from inside the backend/ folder.
"""

import os
import sys
from pathlib import Path

# Ensure repository root is in sys.path and PYTHONPATH
PROJECT_ROOT = Path(__file__).resolve().parent.parent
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

