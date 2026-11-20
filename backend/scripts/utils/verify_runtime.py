#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Runner Script: Verifikasi Runtime & Hardware Environment.
Part of Sushi AI Modular Toolkit.
"""

import sys
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from sushi_ai.core.runtime import verify_runtime_environment

if __name__ == "__main__":
    cfg_arg = sys.argv[1] if len(sys.argv) > 1 else None
    success = verify_runtime_environment(cfg_arg)
    sys.exit(0 if success else 1)

