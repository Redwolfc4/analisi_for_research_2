#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Configuration Utilities for Sushi AI.
Supports robust parsing of experiment configurations with pure-Python fallback
and schema verification for reproducibility.
"""

from pathlib import Path
from typing import Any, Dict, List, Optional, Union
import logging

logger = logging.getLogger("Sushi_AI.Config")


def parse_yaml_value(val_str: str) -> Any:
    """
    Parse a scalar string from simple YAML into appropriate Python data type.
    Handles quotes, booleans, nulls, floats, ints, and raw strings.
    """
    val_str = val_str.strip()
    if val_str.startswith('"'):
        end_idx = val_str.find('"', 1)
        if end_idx != -1:
            return val_str[1:end_idx]
    elif val_str.startswith("'"):
        end_idx = val_str.find("'", 1)
        if end_idx != -1:
            return val_str[1:end_idx]
    else:
        val_str = val_str.split("#")[0].strip()

    val_lower = val_str.lower()
    if val_lower in ("true", "yes", "on"):
        return True
    if val_lower in ("false", "no", "off"):
        return False
    if val_lower in ("null", "~", "none", ""):
        return None

    # Handle inline lists e.g. [42, 100, 2026]
    if val_str.startswith("[") and val_str.endswith("]"):
        items = val_str[1:-1].split(",")
        return [parse_yaml_value(item) for item in items if item.strip()]

    try:
        if "." in val_str or "e" in val_lower:
            return float(val_str)
        return int(val_str)
    except ValueError:
        return val_str


def parse_simple_yaml(text: str) -> Dict[str, Any]:
    """
    Lightweight, pure-Python indented YAML parser without external dependencies.
    Accurately parses hierarchical dictionaries and basic lists.
    """
    lines = text.splitlines()
    root: Dict[str, Any] = {}
    stack: List[tuple] = [(0, root)]

    for line in lines:
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        indent = len(line) - len(line.lstrip(" "))

        while len(stack) > 1 and indent <= stack[-1][0]:
            stack.pop()

        current_dict = stack[-1][1]

        if stripped.startswith("- "):
            item_val = parse_yaml_value(stripped[2:])
            if isinstance(current_dict, list):
                current_dict.append(item_val)
            elif isinstance(current_dict, dict) and stack:
                # The parent might have created a dict for the key, convert to list
                parent_entry = stack[-1]
                parent_container = stack[-2][1] if len(stack) > 1 else None
                # find key in parent
                if parent_container and isinstance(parent_container, dict):
                    for k, v in parent_container.items():
                        if v is current_dict:
                            new_list = [item_val]
                            parent_container[k] = new_list
                            stack[-1] = (parent_entry[0], new_list)
                            break
            continue

        if ":" in stripped:
            parts = stripped.split(":", 1)
            key = parts[0].strip()
            rest = parts[1].strip()

            if rest.startswith("#"):
                rest = ""

            if rest == "":
                new_dict: Dict[str, Any] = {}
                current_dict[key] = new_dict
                stack.append((indent, new_dict))
            else:
                current_dict[key] = parse_yaml_value(rest)
    return root


def load_config(config_path: Union[str, Path]) -> Dict[str, Any]:
    """
    Load configuration from YAML file.
    Prefers PyYAML if installed; falls back to pure-Python parser seamlessly.
    """
    config_path = Path(config_path)
    if not config_path.exists():
        backend_dir = Path(__file__).resolve().parents[2]
        alt_candidates = []
        if "configs" in config_path.parts:
            idx = config_path.parts.index("configs")
            subpath = Path(*config_path.parts[idx:])
            alt_candidates.append(backend_dir / subpath)
            alt_candidates.append(Path("backend") / subpath)
        alt_candidates.append(backend_dir / config_path.name)
        alt_candidates.append(backend_dir / "configs" / config_path.name)

        found = False
        for c in alt_candidates:
            if c.exists():
                config_path = c
                found = True
                break
        if not found:
            raise FileNotFoundError(f"Configuration file not found: {config_path}")

    try:
        import yaml
        with open(config_path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)
    except ImportError:
        logger.debug("PyYAML not found; using pure-Python YAML parser fallback.")
        with open(config_path, "r", encoding="utf-8") as f:
            return parse_simple_yaml(f.read())


def validate_experiment_config(cfg: Dict[str, Any]) -> List[str]:
    """
    Validate that critical experiment configuration keys and hardware constraints exist.
    Returns a list of warning or error messages (empty if valid).
    """
    issues = []
    if "hardware" not in cfg:
        issues.append("Missing 'hardware' section in configuration.")
    else:
        hw = cfg["hardware"]
        if "device" not in hw:
            issues.append("Missing 'hardware.device' setting.")
        if hw.get("workers", 0) > 4:
            issues.append(f"High dataloader worker count ({hw.get('workers')}); recommended <= 2 to prevent RAM thrashing.")

    if "experiments" not in cfg:
        issues.append("Missing 'experiments' section in configuration.")

    if "datasets" not in cfg:
        issues.append("Missing 'datasets' section in configuration.")

    return issues

