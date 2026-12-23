#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Model Metadata & Information Router (Phase 1.1 Registry-Backed)
===============================================================
Resolves active checkpoint identity, SHA-256 verification, class mapping,
and verified evaluation metrics directly from model_registry.json.
Never returns misleading fallback metrics from another checkpoint.
"""

import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from fastapi import APIRouter

from backend.api.core.config import settings
from backend.api.schemas.model_info import ModelInfoResponse
from backend.machine_learning.yolo_service import YoloInferenceService
from sushi_ai.core.class_mapping import (
    get_canonical_private11_classes,
    get_canonical_unified20_classes,
    get_canonical_unified21_classes,
)

router = APIRouter(tags=["Model Info"])


def _match_registry_entry(model_path_str: str, actual_sha: Optional[str] = None) -> Tuple[Optional[str], Optional[Dict[str, Any]], str]:
    """
    Matches the active checkpoint to an exact entry in model_registry.json.
    Returns (model_id, entry_dict, status_code).
    """
    registry = settings.load_model_registry().get("models", {})
    ckpt_path = Path(model_path_str)
    exp_dir_name = ckpt_path.parent.parent.name

    # 1. Exact directory/model_id match
    matched_id: Optional[str] = None
    if exp_dir_name in registry:
        matched_id = exp_dir_name
    else:
        for mid, entry in registry.items():
            if Path(entry.get("checkpoint_path", "")).resolve() == ckpt_path.resolve():
                matched_id = mid
                break

    if matched_id is None:
        return None, None, "METRICS_NOT_AVAILABLE"

    entry = registry[matched_id]
    expected_sha = entry.get("checkpoint_sha256")
    if actual_sha and expected_sha and actual_sha != expected_sha:
        return matched_id, entry, "CHECKPOINT_EVALUATION_MISMATCH"

    return matched_id, entry, "VERIFIED"


def _load_metrics_from_entry(entry: Dict[str, Any]) -> Tuple[Dict[str, float], str]:
    """Loads metrics from the exact evaluation file referenced by registry entry."""
    eval_rel = entry.get("evaluation_metrics_source")
    metrics_key = entry.get("metrics_key")
    if not eval_rel:
        return {}, "METRICS_NOT_AVAILABLE"

    eval_path = settings.PROJECT_ROOT / eval_rel
    if not eval_path.exists():
        return {}, "METRICS_NOT_AVAILABLE"

    try:
        data = json.loads(eval_path.read_text(encoding="utf-8"))
        if metrics_key == "overall_metrics":
            m = data.get("overall_metrics", {})
        else:
            m = data.get("test_internal_v7_metrics", {}).get(metrics_key, {})

        if not m or "map50" not in m:
            return {}, "METRICS_NOT_AVAILABLE"

        return {
            "mAP50": round(float(m["map50"]), 4),
            "mAP50_95": round(float(m["map50_95"]), 4),
            "precision": round(float(m["precision"]), 4),
            "recall": round(float(m["recall"]), 4),
        }, "VERIFIED"
    except Exception:
        return {}, "METRICS_NOT_AVAILABLE"


def _load_metrics_for_checkpoint(model_path_str: str, actual_sha: Optional[str] = None) -> Dict[str, float]:
    """Helper used by Developer Portal & API to fetch exact checkpoint metrics."""
    _, entry, status = _match_registry_entry(model_path_str, actual_sha=actual_sha)
    if entry is None or status != "VERIFIED":
        return {}
    metrics, _ = _load_metrics_from_entry(entry)
    return metrics


def _resolve_active_classes(model_path_str: str) -> List[str]:
    """Resolves canonical classes from loaded YOLO model head or checkpoint path."""
    try:
        yolo_svc = YoloInferenceService.get_instance()
        if yolo_svc.model is not None and hasattr(yolo_svc.model, "names"):
            names = yolo_svc.model.names
            if isinstance(names, dict) and len(names) > 0:
                return [str(names[k]) for k in sorted(names.keys()) if not str(names[k]).startswith(settings.RESERVED_CLASS_PREFIX)]
            if isinstance(names, (list, tuple)) and len(names) > 0:
                return [str(n) for n in names]
    except Exception:
        pass

    path_lower = model_path_str.lower()
    if "21class" in path_lower or "unified_21" in path_lower or "e9_" in path_lower:
        return sorted(get_canonical_unified21_classes())
    if "unified_20" in path_lower or "20class" in path_lower:
        return sorted(get_canonical_unified20_classes())
    return sorted(get_canonical_private11_classes())


@router.get("/model/info", response_model=ModelInfoResponse)
async def get_model_info():
    """
    Returns metadata for the active YOLOv8n model, verified test-set evaluation metrics,
    class support alignment, and checkpoint SHA-256 verification.
    """
    model_path_str = str(settings.MODEL_PATH)
    ckpt_path = Path(model_path_str)
    actual_sha = settings.compute_sha256(ckpt_path) if ckpt_path.exists() else ""

    matched_id, entry, reg_status = _match_registry_entry(model_path_str, actual_sha=actual_sha)
    canonical_classes = _resolve_active_classes(model_path_str)

    if entry is None:
        return ModelInfoResponse(
            active_model_id=ckpt_path.parent.parent.name,
            model_name=settings.MODEL_NAME,
            architecture=settings.MODEL_ARCHITECTURE,
            checkpoint_path=settings.CHECKPOINT_RELATIVE_PATH,
            checkpoint_sha256=actual_sha,
            task=settings.MODEL_TASK,
            trained_epochs=settings.MODEL_EPOCHS,
            target_classes_count=len(canonical_classes),
            model_output_classes=len(canonical_classes),
            evaluated_classes=0,
            unsupported_evaluation_classes=canonical_classes,
            dataset_version="UNKNOWN",
            evaluation_split="NONE",
            evaluation_status="METRICS_NOT_AVAILABLE",
            canonical_classes=canonical_classes,
            performance_metrics={},
            known_scientific_limitations=["Unregistered checkpoint: no verified evaluation metrics available."],
        )

    if reg_status == "CHECKPOINT_EVALUATION_MISMATCH":
        return ModelInfoResponse(
            active_model_id=matched_id or "UNKNOWN",
            model_name=entry.get("model_name", settings.MODEL_NAME),
            architecture=entry.get("architecture", settings.MODEL_ARCHITECTURE),
            checkpoint_path=settings.CHECKPOINT_RELATIVE_PATH,
            checkpoint_sha256=actual_sha,
            task=settings.MODEL_TASK,
            trained_epochs=int(entry.get("epochs", settings.MODEL_EPOCHS)),
            target_classes_count=len(canonical_classes),
            model_output_classes=int(entry.get("model_output_classes", len(canonical_classes))),
            evaluated_classes=0,
            unsupported_evaluation_classes=canonical_classes,
            dataset_version=entry.get("evaluation_dataset_version", "UNKNOWN"),
            evaluation_split=entry.get("evaluation_split", "UNKNOWN"),
            evaluation_status="CHECKPOINT_EVALUATION_MISMATCH",
            canonical_classes=canonical_classes,
            performance_metrics={},
            known_scientific_limitations=["Checkpoint SHA-256 does not match registered evaluation artifact."],
        )

    perf_metrics, eval_status = _load_metrics_from_entry(entry)
    expected_out_classes = int(entry.get("model_output_classes", len(canonical_classes)))
    if len(canonical_classes) != expected_out_classes:
        eval_status = "CHECKPOINT_EVALUATION_MISMATCH"
        perf_metrics = {}

    return ModelInfoResponse(
        active_model_id=matched_id or "UNKNOWN",
        model_name=entry.get("model_name", settings.MODEL_NAME),
        architecture=entry.get("architecture", settings.MODEL_ARCHITECTURE),
        checkpoint_path=settings.CHECKPOINT_RELATIVE_PATH,
        checkpoint_sha256=actual_sha,
        task=settings.MODEL_TASK,
        trained_epochs=int(entry.get("epochs", settings.MODEL_EPOCHS)),
        target_classes_count=len(canonical_classes),
        model_output_classes=expected_out_classes,
        evaluated_classes=int(entry.get("evaluated_classes", len(canonical_classes))),
        unsupported_evaluation_classes=entry.get("unsupported_evaluation_classes", []),
        dataset_version=entry.get("evaluation_dataset_version", "sushi_v7_remediated"),
        evaluation_split=entry.get("evaluation_split", "test_internal"),
        evaluation_status=eval_status,
        canonical_classes=canonical_classes,
        performance_metrics=perf_metrics,
        known_scientific_limitations=entry.get("known_scientific_limitations", []),
    )
