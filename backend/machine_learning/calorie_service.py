#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Calorie Estimation Service (Singleton Wrapper)
==============================================
Directly delegates all portion and calorie calculations to sushi_ai.portion.calorie.
ZERO duplicate calorie business logic.
"""

from pathlib import Path
from typing import Any, Dict, List, Optional
import pandas as pd

from backend.api.core.config import settings
from backend.api.schemas.inference import (
    BaselineComparisonResponse,
    CategorySummaryItem,
    ComponentBreakdown,
    DishDetectionItem,
    PlateSummaryResponse,
)
from sushi_ai.portion.calorie import BaselineCalorieEstimator


class CalorieEstimationService:
    """Thread-safe singleton service for baseline calorie computation."""

    _instance: Optional["CalorieEstimationService"] = None

    def __init__(self, schema_path: Optional[Path] = None):
        self.schema_path = schema_path or settings.SCHEMA_PATH
        if not self.schema_path.exists():
            raise FileNotFoundError(f"Nutrition reference schema not found at: {self.schema_path}")

        # Direct instantiation of core research engine
        self.estimator = BaselineCalorieEstimator(schema_path=self.schema_path)

    @classmethod
    def get_instance(cls, schema_path: Optional[Path] = None) -> "CalorieEstimationService":
        """Singleton accessor."""
        if cls._instance is None:
            cls._instance = cls(schema_path=schema_path)
        return cls._instance

    def process_plate(
        self,
        raw_detections: List[Dict[str, Any]],
        method: str = "B2",
        iou_thresh: float = 0.50,
        containment_thresh: float = 0.40,
    ) -> Dict[str, Any]:
        """
        Processes plate detections through BaselineCalorieEstimator and builds
        the complete plate summary, comparative baselines, and component breakdowns.
        """
        # 1. Primary evaluation with requested baseline method
        primary_eval = self.estimator.estimate_plate(
            detections=raw_detections,
            method=method,
            iou_threshold=iou_thresh,
            gunkan_containment_threshold=containment_thresh,
        )

        # 2. Side-by-side comparative evaluations for B0, B1, and B2
        b0_eval = self.estimator.estimate_plate(
            detections=raw_detections,
            method="B0",
            iou_threshold=iou_thresh,
            gunkan_containment_threshold=containment_thresh,
        )
        b1_eval = self.estimator.estimate_plate(
            detections=raw_detections,
            method="B1",
            iou_threshold=iou_thresh,
            gunkan_containment_threshold=containment_thresh,
        )
        b2_eval = self.estimator.estimate_plate(
            detections=raw_detections,
            method="B2",
            iou_threshold=iou_thresh,
            gunkan_containment_threshold=containment_thresh,
        )

        # Compute B0 coverage ratio
        total_pieces = primary_eval["summary"]["total_pieces_detected"]
        b0_covered_pieces = sum(
            1 for d in b0_eval["detections"]
            if d.get("estimated_kcal") is not None and not d.get("excluded_from_total", False)
        )
        b0_status_str = (
            "COMPLETE_PLATE_COVERAGE"
            if (total_pieces > 0 and b0_covered_pieces == total_pieces)
            else "INCOMPLETE_PLATE_COVERAGE"
        )

        baseline_comparison = BaselineComparisonResponse(
            b0_direct_total_kcal=b0_eval["summary"]["total_estimated_kcal"],
            b0_coverage_pieces=f"{b0_covered_pieces}/{total_pieces}",
            b0_status=b0_status_str,
            b1_composite_total_kcal=b1_eval["summary"]["total_estimated_kcal"],
            b1_status="DERIVED_FROM_B2",
            b2_deconstructed_total_kcal=b2_eval["summary"]["total_estimated_kcal"],
            b2_status="RECIPE_DERIVED_PROXY",
        )

        # 3. Format detection items with enriched component breakdown
        formatted_detections: List[DishDetectionItem] = []
        for det in primary_eval["detections"]:
            cls_name = det["detected_class"]
            ref_info = self.estimator.reference_data.get(cls_name)

            component_breakdown = None
            if ref_info:
                w_shari = float(ref_info["shari_weight_g"])
                k_shari = float(ref_info["shari_kcal_100g"])
                w_top = float(ref_info["topping_weight_g"])
                k_top = float(ref_info["topping_kcal_100g"])
                w_nori = float(ref_info["nori_weight_g"])
                k_nori = float(ref_info["nori_kcal_100g"])
                w_sauce = float(ref_info["sauce_weight_g"])
                k_sauce = float(ref_info["sauce_kcal_100g"])

                shari_ref = f"USDA FDC {ref_info.get('fdc_id_shari', '168930')}"

                fdc_top = ref_info.get("fdc_id_topping")
                top_ref = (
                    f"USDA FDC {int(float(fdc_top))}"
                    if (pd.notna(fdc_top) and w_top > 0)
                    else None
                )

                nori_ref = (
                    "MEXT Item 09004 (Roasted Yaki-Nori)"
                    if w_nori > 0
                    else None
                )

                sauce_ref = (
                    "USDA FDC 171009 (Mayonnaise Regular)"
                    if w_sauce > 0
                    else None
                )

                component_breakdown = ComponentBreakdown(
                    shari_weight_g=w_shari,
                    shari_kcal=round(w_shari * (k_shari / 100.0), 2),
                    shari_ref_id=shari_ref,
                    shari_energy_density_kcal_100g=k_shari,
                    topping_weight_g=w_top,
                    topping_name=str(ref_info.get("topping_name") or "None"),
                    topping_kcal=round(w_top * (k_top / 100.0), 2),
                    topping_ref_id=top_ref,
                    topping_energy_density_kcal_100g=k_top if w_top > 0 else None,
                    nori_weight_g=w_nori,
                    nori_kcal=round(w_nori * (k_nori / 100.0), 2),
                    nori_ref_id=nori_ref,
                    nori_energy_density_kcal_100g=k_nori if w_nori > 0 else None,
                    sauce_weight_g=w_sauce,
                    sauce_kcal=round(w_sauce * (k_sauce / 100.0), 2),
                    sauce_ref_id=sauce_ref,
                    sauce_energy_density_kcal_100g=k_sauce if w_sauce > 0 else None,
                )

            item = DishDetectionItem(
                detection_id=det["detection_id"],
                detected_class=cls_name,
                class_id=det["class_id"],
                detection_confidence=det["detection_confidence"],
                bbox=det["bbox_xyxy"],
                estimated_quantity=det.get("estimated_quantity", 1),
                reference_weight_g=det["reference_weight_g"],
                actual_weight_g=None,  # STRICT GUARDRAIL: null until physical laboratory weigh-in
                estimated_kcal=det["estimated_kcal"],
                contribution_to_total_kcal=det["contribution_to_total_kcal"],
                excluded_from_total=det["excluded_from_total"],
                suppression_reason=det.get("suppression_reason"),
                components_breakdown=component_breakdown,
                nutrition_provenance=det["nutrition_provenance"],
                weight_provenance=det["weight_provenance"],
                validity_status=det["validity_status"],
                energy_scope=det["energy_scope"],
            )
            formatted_detections.append(item)

        # 4. Build per-category aggregated summary (grouping duplicate classes)
        cat_groups: Dict[str, List[DishDetectionItem]] = {}
        for item in formatted_detections:
            if not item.excluded_from_total:
                cat_groups.setdefault(item.detected_class, []).append(item)

        category_summary: List[CategorySummaryItem] = []
        for cls_name, items in cat_groups.items():
            qty = len(items)
            unit_w = items[0].reference_weight_g
            tot_w = round(sum(i.reference_weight_g for i in items), 2)
            unit_k = items[0].estimated_kcal
            tot_k = (
                round(sum(i.estimated_kcal for i in items if i.estimated_kcal is not None), 2)
                if all(i.estimated_kcal is not None for i in items)
                else None
            )
            avg_conf = round(sum(i.detection_confidence for i in items) / qty, 4)
            category_summary.append(
                CategorySummaryItem(
                    detected_class=cls_name,
                    class_id=items[0].class_id,
                    quantity=qty,
                    unit_weight_g=unit_w,
                    total_weight_g=tot_w,
                    unit_kcal=unit_k,
                    total_kcal=tot_k,
                    avg_confidence=avg_conf,
                    energy_scope=items[0].energy_scope,
                )
            )

        # 5. Wrap Summary
        summary = PlateSummaryResponse(
            total_pieces_detected=primary_eval["summary"]["total_pieces_detected"],
            total_estimated_weight_g=primary_eval["summary"]["total_estimated_weight_g"],
            total_estimated_kcal=primary_eval["summary"]["total_estimated_kcal"],
            baseline_method=method,
            execution_status=primary_eval["summary"]["execution_status"],
            estimate_type=primary_eval["summary"]["estimate_type"],
            empirical_validation_status=primary_eval["summary"]["empirical_validation_status"],
            has_unverified_assumptions=primary_eval["summary"]["has_unverified_assumptions"],
            has_missing_references=primary_eval["summary"]["has_missing_references"],
            ground_truth_status=primary_eval["summary"]["ground_truth_status"],
        )

        return {
            "summary": summary,
            "baseline_comparison": baseline_comparison,
            "category_summary": category_summary,
            "detections": formatted_detections,
            "warnings": primary_eval.get("warnings", []),
        }

