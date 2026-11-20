#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Canonical Class Mapping Utilities for Sushi AI
==============================================
Reads class mappings directly from official dataset YAML definitions:
- Private11: extracted/sushi_dua_tahap/private11/data.yaml
- Public10 : extracted/sushi_dua_tahap/public10/data.yaml

Provides a single authoritative source of truth for class IDs and names,
preventing discrepancy between YOLO detection heads, regression pipelines,
and nutritional databases.
"""

from pathlib import Path
from typing import Dict, List, Optional, Set
import logging

from sushi_ai.core.config import load_config

logger = logging.getLogger("Sushi_AI.ClassMapping")

def _find_dataset_yaml(rel_path: str) -> Path:
    candidates = [
        Path(__file__).resolve().parents[2] / rel_path,
        Path("backend") / rel_path,
        Path(rel_path),
    ]
    for c in candidates:
        if c.exists():
            return c
    return candidates[0]

DEFAULT_PRIVATE11_YAML = _find_dataset_yaml("extracted/sushi_dua_tahap/private11/data.yaml")
DEFAULT_PUBLIC10_YAML = _find_dataset_yaml("extracted/sushi_dua_tahap/public10/data.yaml")

# Authoritative hardcoded fallback matching extracted dataset YAML exactly
CANONICAL_PRIVATE11_NAMES: List[str] = [
    "aburi_salmon_nigiri",        # ID 0
    "aburi_salmon_nigiri_mayo",   # ID 1
    "corn_mayo_gunkan",           # ID 2
    "gunkan_nori",                # ID 3 (Component/Ambiguous)
    "kani_nigiri",                # ID 4
    "kani_salad_inari",           # ID 5
    "kappa_maki",                 # ID 6
    "tamago_kani_uramaki",        # ID 7
    "tamago_maki",                # ID 8
    "tamago_nigiri",              # ID 9
    "tobiko_gunkan",              # ID 10
]

CANONICAL_PUBLIC10_NAMES: List[str] = [
    "arctic_surf_clam",           # ID 0
    "capelin_roe",                # ID 1
    "crab_meat",                  # ID 2
    "fried_tofu_pouch",           # ID 3
    "octopus",                    # ID 4
    "salmon",                     # ID 5
    "shrimp",                     # ID 6
    "tamagoyaki",                 # ID 7
    "tilapia",                    # ID 8
    "tuna",                       # ID 9
]


def load_canonical_private11_mapping(yaml_path: Optional[Path] = None) -> Dict[int, str]:
    """
    Reads the authoritative Private11 class mapping from data.yaml.
    Falls back to canonical list if file is inaccessible.
    """
    path = yaml_path or DEFAULT_PRIVATE11_YAML
    if path.exists():
        try:
            data = load_config(path)
            names = data.get("names", [])
            if isinstance(names, list) and len(names) > 0:
                return {i: str(name) for i, name in enumerate(names)}
            elif isinstance(names, dict):
                return {int(k): str(v) for k, v in names.items()}
        except Exception as e:
            logger.warning("Failed to parse %s (%s). Using canonical fallback.", path, e)

    return {i: name for i, name in enumerate(CANONICAL_PRIVATE11_NAMES)}


def load_canonical_public10_mapping(yaml_path: Optional[Path] = None) -> Dict[int, str]:
    """
    Reads the authoritative Public10 class mapping from data.yaml.
    """
    path = yaml_path or DEFAULT_PUBLIC10_YAML
    if path.exists():
        try:
            data = load_config(path)
            names = data.get("names", [])
            if isinstance(names, list) and len(names) > 0:
                return {i: str(name) for i, name in enumerate(names)}
            elif isinstance(names, dict):
                return {int(k): str(v) for k, v in names.items()}
        except Exception as e:
            logger.warning("Failed to parse %s (%s). Using canonical fallback.", path, e)

    return {i: name for i, name in enumerate(CANONICAL_PUBLIC10_NAMES)}


def get_canonical_private11_classes() -> Set[str]:
    """Returns the set of all official Private11 class names."""
    return set(load_canonical_private11_mapping().values())


def validate_private11_class_name(class_name: str) -> bool:
    """Checks whether a class_name belongs to the official Private11 dataset."""
    return class_name.strip() in get_canonical_private11_classes()
