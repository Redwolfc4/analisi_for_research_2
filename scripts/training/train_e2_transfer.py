#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Runner Script: Pelatihan E2 Two-Stage Transfer Learning (Public10 -> Private11).
Part of Sushi AI Modular Toolkit.
"""

import sys
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from sushi_ai.training.pipelines import run_e2_pipeline

if __name__ == "__main__":
    run_e2_pipeline()

