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
from sushi_ai.core.runtime import resolve_project_path

logger = logging.getLogger("Sushi_AI.ClassMapping")

DEFAULT_PRIVATE11_YAML = resolve_project_path("extracted/sushi_dua_tahap/private11/data.yaml")
DEFAULT_PUBLIC10_YAML = resolve_project_path("extracted/sushi_dua_tahap/public10/data.yaml")
DEFAULT_UNIFIED20_YAML = resolve_project_path("data/sushi_v3_curated/data.yaml")
DEFAULT_UNIFIED21_YAML = resolve_project_path("data/sushi_v6_curated/data.yaml")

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

CANONICAL_UNIFIED20_NAMES: List[str] = [
    "hokkigai_surf_clam_nigiri",   # ID 0
    "capelin_roe_gunkan",          # ID 1
    "crab_meat_nigiri",            # ID 2
    "plain_inari",                 # ID 3
    "tako_octopus_nigiri",         # ID 4
    "salmon_nigiri",               # ID 5
    "ebi_shrimp_nigiri",           # ID 6
    "tamago_nigiri_classic",       # ID 7
    "tilapia_nigiri",              # ID 8
    "maguro_tuna_nigiri",          # ID 9
    "aburi_salmon_nigiri",         # ID 10
    "aburi_salmon_nigiri_mayo",    # ID 11
    "corn_mayo_gunkan",            # ID 12
    "kani_nigiri",                 # ID 13
    "kani_salad_inari",            # ID 14
    "kappa_maki",                  # ID 15
    "tamago_kani_uramaki",         # ID 16
    "tamago_maki",                 # ID 17
    "tamago_nigiri",               # ID 18
    "tobiko_gunkan",               # ID 19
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


def load_canonical_unified20_mapping(yaml_path: Optional[Path] = None) -> Dict[int, str]:
    """
    Reads the authoritative Unified 20-class mapping from data.yaml.
    Falls back to canonical list if file is inaccessible.
    """
    path = yaml_path or DEFAULT_UNIFIED20_YAML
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

    return {i: name for i, name in enumerate(CANONICAL_UNIFIED20_NAMES)}


def get_canonical_unified20_classes() -> Set[str]:
    """Returns the set of all official Unified 20 class names."""
    return set(load_canonical_unified20_mapping().values())


def validate_unified20_class_name(class_name: str) -> bool:
    """Checks whether a class_name belongs to the official Unified 20 dataset."""
    return class_name.strip() in get_canonical_unified20_classes()


CANONICAL_UNIFIED21_NAMES: List[str] = [
    "hokkigai_surf_clam_nigiri",   # ID 0
    "capelin_roe_gunkan",          # ID 1
    "crab_meat_nigiri",            # ID 2
    "plain_inari",                 # ID 3
    "tako_octopus_nigiri",         # ID 4
    "salmon_nigiri",               # ID 5
    "ebi_shrimp_nigiri",           # ID 6
    "tamago_nigiri_classic",       # ID 7
    "tilapia_nigiri",              # ID 8
    "maguro_tuna_nigiri",          # ID 9
    "aburi_salmon_nigiri",         # ID 10
    "aburi_salmon_nigiri_mayo",    # ID 11
    "corn_mayo_gunkan",            # ID 12
    "gunkan_nori",                 # ID 13 (Component/Ambiguous)
    "kani_nigiri",                 # ID 14
    "kani_salad_inari",            # ID 15
    "kappa_maki",                  # ID 16
    "tamago_kani_uramaki",         # ID 17
    "tamago_maki",                 # ID 18
    "tamago_nigiri",               # ID 19
    "tobiko_gunkan",               # ID 20
]


def load_canonical_unified21_mapping(yaml_path: Optional[Path] = None) -> Dict[int, str]:
    """
    Reads the authoritative Unified 21-class mapping from data.yaml.
    Falls back to canonical list if file is inaccessible.
    """
    path = yaml_path or DEFAULT_UNIFIED21_YAML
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

    return {i: name for i, name in enumerate(CANONICAL_UNIFIED21_NAMES)}


def get_canonical_unified21_classes() -> Set[str]:
    """Returns the set of all official Unified 21 class names."""
    return set(load_canonical_unified21_mapping().values())

