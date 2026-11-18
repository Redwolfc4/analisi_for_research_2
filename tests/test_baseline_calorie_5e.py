#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unit Tests for Tahap 5E Fase 2: Baseline Calorie Estimation Engine
==================================================================
Covers the 11 mandatory audit and verification conditions:
1. All 11 Private11 class IDs recognized and processed.
2. Formulations of B0, B1, and B2.
3. Multi-piece sushi counting on a plate.
4. Prevention of duplicate detection / double-counting via IoU suppression.
5. Handling of gunkan_nori (subsumed when overlapping vs isolated warning).
6. Missing nutrition references handling (yielding null, not zero).
7. Strict distinction between null and zero in output schema.
8. Arithmetic accuracy against manual component calculations.
9. Input error handling and corrupted image resilience.
10. Complete provenance and validity status tracking.
11. Mathematical equivalence between B1 and B2 when B1 is derived from B2.

Author: Sushi AI Research Team
License: Apache 2.0
"""

import math
import tempfile
import unittest
from pathlib import Path
from typing import Dict, List
import cv2
import numpy as np

from sushi_ai.core.class_mapping import get_canonical_private11_classes
from sushi_ai.portion.calorie import (
    BaselineCalorieEstimator,
    calculate_containment,
    calculate_iou_bbox,
)
from scripts.evaluation.estimate_calories_baseline import run_baseline_inference


class TestBaselineCalorie5E(unittest.TestCase):
    def setUp(self):
        self.estimator = BaselineCalorieEstimator()
        self.canonical_classes = get_canonical_private11_classes()

    def test_01_all_11_class_ids_recognized(self):
        """Condition 1: All 11 Private11 classes are present and mapped in reference schema."""
        self.assertEqual(len(self.canonical_classes), 11)
        for cls_name in self.canonical_classes:
            self.assertIn(
                cls_name,
                self.estimator.reference_data,
                f"Class '{cls_name}' missing from BaselineCalorieEstimator schema!",
            )
            ref = self.estimator.reference_data[cls_name]
            self.assertGreaterEqual(ref["class_id"], 0)
            self.assertLessEqual(ref["class_id"], 10)
            self.assertGreater(ref["total_weight_g"], 0.0)

    def test_02_formulations_b0_b1_b2(self):
        """Condition 2: Proper execution and output structure of B0, B1, and B2 formulas."""
        # Test on aburi_salmon_nigiri
        # B2: Component decomposition
        k_b2, n_b2, w_b2, v_b2, det_b2 = self.estimator.calculate_piece_energy("aburi_salmon_nigiri", method="B2")
        self.assertIsNotNone(k_b2)
        self.assertEqual(n_b2, "RECIPE_DERIVED_PROXY")
        self.assertEqual(w_b2, "UNVERIFIED_PORTION_ASSUMPTION")
        # Manual check: 20*1.30 + 14*2.08 = 26.0 + 29.12 = 55.12
        self.assertAlmostEqual(k_b2, 55.12, places=2)

        # B1: Composite density
        k_b1, n_b1, w_b1, v_b1, det_b1 = self.estimator.calculate_piece_energy("aburi_salmon_nigiri", method="B1")
        self.assertIsNotNone(k_b1)
        self.assertEqual(n_b1, "DERIVED_FROM_B2")
        self.assertAlmostEqual(k_b1, 55.12, delta=0.05)

        # B0: Direct piece lookup (has 52.0 from FNDDS survey)
        k_b0, n_b0, w_b0, v_b0, det_b0 = self.estimator.calculate_piece_energy("aburi_salmon_nigiri", method="B0")
        self.assertIsNotNone(k_b0)
        self.assertEqual(k_b0, 52.0)
        self.assertEqual(n_b0, "FNDDS_OR_MEXT_DIRECT_SURVEY")

    def test_03_multi_piece_sushi_counting(self):
        """Condition 3: Counting multiple separate pieces on a plate."""
        dets = [
            {"bbox": [50, 50, 150, 150], "class_name": "aburi_salmon_nigiri", "confidence": 0.92},
            {"bbox": [200, 50, 300, 150], "class_name": "tamago_nigiri", "confidence": 0.88},
            {"bbox": [350, 50, 450, 150], "class_name": "kappa_maki", "confidence": 0.85},
        ]
        res = self.estimator.estimate_plate(dets, method="B2")
        summary = res["summary"]
        self.assertEqual(summary["total_pieces_detected"], 3)
        # Weights: 34 + 38 + 18 = 90g
        self.assertAlmostEqual(summary["total_estimated_weight_g"], 90.0, places=1)
        # Calories: 55.12 + 55.15 + 19.32 = 129.59 kcal
        self.assertIsNotNone(summary["total_estimated_kcal"])
        self.assertAlmostEqual(summary["total_estimated_kcal"], 129.59, places=1)

    def test_04_prevention_of_double_counting_via_nms(self):
        """Condition 4: Prevention of double-counting via IoU suppression."""
        # Two bounding boxes heavily overlapping over the same physical salmon nigiri
        dets = [
            {"bbox": [100, 100, 200, 200], "class_name": "aburi_salmon_nigiri", "confidence": 0.95},
            {"bbox": [105, 102, 202, 198], "class_name": "aburi_salmon_nigiri", "confidence": 0.70},
        ]
        res = self.estimator.estimate_plate(dets, method="B2", iou_threshold=0.50)
        summary = res["summary"]
        self.assertEqual(summary["total_pieces_detected"], 1)
        self.assertTrue(any("Duplicate bounding box suppressed" in w for w in res["warnings"]))

    def test_05_handling_gunkan_nori_subsumption_and_isolated(self):
        """Condition 5: gunkan_nori is subsumed when overlapping, or flagged when isolated."""
        # Case A: gunkan_nori inside tobiko_gunkan -> Subsumed (0 extra kcal)
        dish_box = [100, 100, 250, 250]
        nori_box = [110, 110, 240, 240]  # Fully contained within dish
        dets_subsumed = [
            {"bbox": dish_box, "class_name": "tobiko_gunkan", "confidence": 0.90},
            {"bbox": nori_box, "class_name": "gunkan_nori", "confidence": 0.65},
        ]
        res_a = self.estimator.estimate_plate(dets_subsumed, method="B2")
        self.assertEqual(res_a["summary"]["total_pieces_detected"], 1)
        self.assertEqual(len(res_a["detections"]), 2)
        # The gunkan_nori detection must have estimated_quantity = 0 and estimated_kcal = 0.0
        nori_det = [d for d in res_a["detections"] if d["detected_class"] == "gunkan_nori"][0]
        self.assertEqual(nori_det["estimated_quantity"], 0)
        self.assertEqual(nori_det["estimated_kcal"], 0.0)
        self.assertEqual(nori_det["validity_status"], "SUBSUMED_COMPONENT")

        # Case B: Isolated gunkan_nori -> Excluded from piece count, status AMBIGUOUS_COMPONENT
        dets_isolated = [
            {"bbox": [300, 300, 400, 400], "class_name": "gunkan_nori", "confidence": 0.80}
        ]
        res_b = self.estimator.estimate_plate(dets_isolated, method="B2")
        self.assertEqual(res_b["summary"]["total_pieces_detected"], 0)
        self.assertIsNone(res_b["summary"]["total_estimated_kcal"])
        self.assertTrue(any("Isolated gunkan_nori detected" in w for w in res_b["warnings"]))

    def test_06_missing_nutrition_references_handling(self):
        """Condition 6: Missing nutrition references return null, not zero."""
        # Under method B0, classes without survey entries (e.g. aburi_salmon_nigiri_mayo) must return null
        k_val, n_prov, w_prov, v_stat, _ = self.estimator.calculate_piece_energy("aburi_salmon_nigiri_mayo", method="B0")
        self.assertIsNone(k_val)
        self.assertEqual(n_prov, "REFERENCE_UNAVAILABLE")
        self.assertEqual(v_stat, "REFERENCE_UNAVAILABLE")

    def test_07_strict_distinction_between_null_and_zero(self):
        """Condition 7: Strict distinction between null and zero in output schema."""
        dets = [
            {"bbox": [50, 50, 150, 150], "class_name": "aburi_salmon_nigiri_mayo", "confidence": 0.90}
        ]
        # Under B0, result must be None/null, NOT 0.0!
        res_b0 = self.estimator.estimate_plate(dets, method="B0")
        det_entry = res_b0["detections"][0]
        self.assertIsNone(det_entry["estimated_kcal"])
        self.assertNotEqual(det_entry["estimated_kcal"], 0.0)
        self.assertIsNone(res_b0["summary"]["total_estimated_kcal"])

        # Under B2, result is a positive float
        res_b2 = self.estimator.estimate_plate(dets, method="B2")
        self.assertIsNotNone(res_b2["detections"][0]["estimated_kcal"])
        self.assertGreater(res_b2["detections"][0]["estimated_kcal"], 0.0)

    def test_08_arithmetic_accuracy_against_manual_calculations(self):
        """Condition 8: Arithmetic accuracy against manual component calculations."""
        # Test corn_mayo_gunkan under B2:
        # Shari: 19g * 130 kcal / 100 = 24.70 kcal
        # Corn: 11g * 96 kcal / 100 = 10.56 kcal
        # Nori: 2g * 297 kcal / 100 = 5.94 kcal (MEXT roasted yaki-nori)
        # Mayo: 4g * 680 kcal / 100 = 27.20 kcal
        # Total = 24.70 + 10.56 + 5.94 + 27.20 = 68.40 kcal
        expected = (19 * 1.30) + (11 * 0.96) + (2 * 2.97) + (4 * 6.80)
        k_val, _, _, _, details = self.estimator.calculate_piece_energy("corn_mayo_gunkan", method="B2")
        self.assertAlmostEqual(k_val, expected, places=2)
        self.assertAlmostEqual(k_val, 68.40, places=2)

    def test_09_input_error_handling_and_corrupt_images(self):
        """Condition 9: Error handling on non-existent or corrupted image paths."""
        with tempfile.TemporaryDirectory() as tmpdir:
            corrupt_img = Path(tmpdir) / "corrupt.jpg"
            with open(corrupt_img, "wb") as f:
                f.write(b"NOT_A_VALID_IMAGE_HEADER_12345")

            results = run_baseline_inference([corrupt_img])
            self.assertEqual(len(results), 1)
            self.assertEqual(results[0]["status"], "IMAGE_CORRUPT_OR_UNREADABLE")
            self.assertIsNone(results[0]["summary"]["total_estimated_kcal"])
            self.assertTrue(any("Failed to decode" in w for w in results[0]["warnings"]))

    def test_10_provenance_and_validity_status_tracking(self):
        """Condition 10: Complete metadata provenance and validity status in output."""
        dets = [
            {"bbox": [10, 10, 80, 80], "class_name": "kani_nigiri", "confidence": 0.85}
        ]
        res = self.estimator.estimate_plate(dets, method="B2")
        d = res["detections"][0]
        self.assertEqual(d["weight_provenance"], "UNVERIFIED_PORTION_ASSUMPTION")
        self.assertEqual(d["nutrition_provenance"], "RECIPE_DERIVED_PROXY")
        self.assertEqual(d["validity_status"], "RECIPE_DERIVED_PROXY")
        self.assertIsNone(d["actual_weight_g"])  # Actual weight is strictly null

    def test_11_mathematical_equivalence_b1_and_b2(self):
        """Condition 11: Exact mathematical equivalence between B1 and B2 when B1 is derived from B2."""
        for cls_name in self.canonical_classes:
            k_b2, _, _, _, _ = self.estimator.calculate_piece_energy(cls_name, method="B2")
            k_b1, n_prov_b1, _, _, _ = self.estimator.calculate_piece_energy(cls_name, method="B1")

            self.assertIsNotNone(k_b2)
            self.assertIsNotNone(k_b1)
            self.assertEqual(n_prov_b1, "DERIVED_FROM_B2")
            # B1 and B2 must match within rounding tolerance (< 0.1 kcal)
            self.assertAlmostEqual(
                k_b1,
                k_b2,
                delta=0.1,
                msg=f"Class '{cls_name}' B1 ({k_b1}) does not match B2 ({k_b2})!",
            )


if __name__ == "__main__":
    unittest.main()
