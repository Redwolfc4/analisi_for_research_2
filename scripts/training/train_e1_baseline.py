#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Runner Script: Pelatihan E1 Baseline Private11 (11 Kelas Hidangan).
Part of Sushi AI Modular Toolkit.
"""

import sys
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from sushi_ai.training.pipelines import run_e1_pipeline

if __name__ == "__main__":
    run_e1_pipeline()

