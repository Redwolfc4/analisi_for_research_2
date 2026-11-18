#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Runner Script: Pelatihan E3 Standalone Public10 (10 Kelas Bahan & Topping).
Part of Sushi AI Modular Toolkit.
"""

import sys
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from sushi_ai.training.pipelines import run_e3_pipeline

if __name__ == "__main__":
    run_e3_pipeline()

