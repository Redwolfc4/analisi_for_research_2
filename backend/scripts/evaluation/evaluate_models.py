#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Runner Script: Evaluasi Terpadu & Dual-Model Fusion E4 dengan Anti-Double Counting.
Part of Sushi AI Modular Toolkit.
"""

import sys
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from sushi_ai.evaluation.benchmark import run_evaluation_cli

if __name__ == "__main__":
    run_evaluation_cli()

