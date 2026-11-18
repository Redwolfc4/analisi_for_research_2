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
        # Case A: gunkan_nori inside tobiko_gunkan -> Subsumed (excluded from total, estimated_kcal=None)
        dish_box = [100, 100, 250, 250]
        nori_box = [110, 110, 240, 240]  # Fully contained within dish
        dets_subsumed = [
            {"bbox": dish_box, "class_name": "tobiko_gunkan", "confidence": 0.90},
            {"bbox": nori_box, "class_name": "gunkan_nori", "confidence": 0.65},
        ]
        res_a = self.estimator.estimate_plate(dets_subsumed, method="B2")
        self.assertEqual(res_a["summary"]["total_pieces_detected"], 1)
        self.assertEqual(len(res_a["detections"]), 2)
        # The gunkan_nori detection must have estimated_quantity = 0, estimated_kcal = None, and contribution = 0.0
        nori_det = [d for d in res_a["detections"] if d["detected_class"] == "gunkan_nori"][0]
        self.assertEqual(nori_det["estimated_quantity"], 0)
        self.assertIsNone(nori_det["estimated_kcal"])
        self.assertEqual(nori_det["contribution_to_total_kcal"], 0.0)
        self.assertTrue(nori_det["excluded_from_total"])
        self.assertEqual(nori_det["suppression_reason"], "SUBSUMED_INTO_GUNKAN_DISH")
        self.assertEqual(nori_det["validity_status"], "AMBIGUOUS_COMPONENT")

        # Case B: Isolated gunkan_nori -> Excluded from piece count, status AMBIGUOUS_COMPONENT
        dets_isolated = [
            {"bbox": [300, 300, 400, 400], "class_name": "gunkan_nori", "confidence": 0.80}
        ]
        res_b = self.estimator.estimate_plate(dets_isolated, method="B2")
        self.assertEqual(res_b["summary"]["total_pieces_detected"], 0)
        self.assertIsNone(res_b["summary"]["total_estimated_kcal"])
        self.assertTrue(any("Isolated gunkan_nori detected" in w for w in res_b["warnings"]))
        iso_det = res_b["detections"][0]
        self.assertTrue(iso_det["excluded_from_total"])
        self.assertIsNone(iso_det["estimated_kcal"])
        self.assertEqual(iso_det["suppression_reason"], "ISOLATED_AMBIGUOUS_COMPONENT")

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

    def test_12_aburi_salmon_mayo_distinction(self):
        """Condition 12: Independent verification that aburi salmon plain has no mayo, while aburi mayo has 4g mayo."""
        plain_ref = self.estimator.reference_data["aburi_salmon_nigiri"]
        mayo_ref = self.estimator.reference_data["aburi_salmon_nigiri_mayo"]

        # Plain aburi: 20g shari + 14g salmon + 0g mayo
        self.assertEqual(plain_ref["shari_weight_g"], 20.0)
        self.assertEqual(plain_ref["topping_weight_g"], 14.0)
        self.assertEqual(plain_ref["sauce_weight_g"], 0.0)
        self.assertEqual(plain_ref["total_weight_g"], 34.0)
        expected_plain_kcal = round(20.0 * 1.30 + 14.0 * 2.08, 2)  # 26.0 + 29.12 = 55.12
        self.assertEqual(expected_plain_kcal, 55.12)
        self.assertAlmostEqual(plain_ref["b2_calculated_kcal"], 55.12, places=2)

        # Mayo aburi: 20g shari + 14g salmon + 4g mayo
        self.assertEqual(mayo_ref["shari_weight_g"], 20.0)
        self.assertEqual(mayo_ref["topping_weight_g"], 14.0)
        self.assertEqual(mayo_ref["sauce_weight_g"], 4.0)
        self.assertEqual(mayo_ref["total_weight_g"], 38.0)
        expected_mayo_kcal = round(20.0 * 1.30 + 14.0 * 2.08 + 4.0 * 6.80, 2)  # 26.0 + 29.12 + 27.20 = 82.32
        self.assertEqual(expected_mayo_kcal, 82.32)
        self.assertAlmostEqual(mayo_ref["b2_calculated_kcal"], 82.32, places=2)

        # They must be strictly distinct
        self.assertNotEqual(plain_ref["b2_calculated_kcal"], mayo_ref["b2_calculated_kcal"])

    def test_13_exact_csv_runtime_arithmetic(self):
        """Condition 13: Exact mathematical verification of all CSV rows against independent calculation."""
        for cls_name, row in self.estimator.reference_data.items():
            shari_w = row["shari_weight_g"]
            shari_k = row["shari_kcal_100g"]
            top_w = row["topping_weight_g"]
            top_k = row["topping_kcal_100g"]
            nori_w = row["nori_weight_g"]
            nori_k = row["nori_kcal_100g"]
            sauce_w = row["sauce_weight_g"]
            sauce_k = row["sauce_kcal_100g"]
            tot_w = row["total_weight_g"]
            b2_csv = row["b2_calculated_kcal"]
            b1_csv = row["b1_composite_density_kcal_100g"]

            # Independent expected calculation
            expected_tot_w = shari_w + top_w + nori_w + sauce_w
            self.assertAlmostEqual(tot_w, expected_tot_w, places=2, msg=f"Weight mismatch in {cls_name}")

            expected_b2 = (shari_w * shari_k + top_w * top_k + nori_w * nori_k + sauce_w * sauce_k) / 100.0
            self.assertAlmostEqual(b2_csv, expected_b2, places=2, msg=f"B2 calorie mismatch in {cls_name}")

            if tot_w > 0:
                expected_b1_dens = (expected_b2 / tot_w) * 100.0
                self.assertAlmostEqual(b1_csv, expected_b1_dens, places=2, msg=f"B1 density mismatch in {cls_name}")

    def test_14_subsumed_component_semantics(self):
        """Condition 14: Subsumed component has excluded_from_total=True, estimated_kcal=None, contribution=0.0."""
        dets = [
            {"bbox": [100, 100, 250, 250], "class_name": "corn_mayo_gunkan", "confidence": 0.90},
            {"bbox": [110, 110, 240, 240], "class_name": "gunkan_nori", "confidence": 0.70},
        ]
        res = self.estimator.estimate_plate(dets, method="B2")
        self.assertEqual(res["summary"]["total_pieces_detected"], 1)
        subsumed = [d for d in res["detections"] if d["detected_class"] == "gunkan_nori"][0]
        self.assertTrue(subsumed["excluded_from_total"])
        self.assertIsNone(subsumed["estimated_kcal"])
        self.assertEqual(subsumed["contribution_to_total_kcal"], 0.0)
        self.assertEqual(subsumed["suppression_reason"], "SUBSUMED_INTO_GUNKAN_DISH")
        self.assertEqual(subsumed["validity_status"], "AMBIGUOUS_COMPONENT")

    def test_15_isolated_gunkan_nori_semantics(self):
        """Condition 15: Isolated gunkan_nori has excluded_from_total=True, reason=ISOLATED_AMBIGUOUS_COMPONENT."""
        dets = [
            {"bbox": [200, 200, 300, 300], "class_name": "gunkan_nori", "confidence": 0.85}
        ]
        res = self.estimator.estimate_plate(dets, method="B2")
        self.assertEqual(res["summary"]["total_pieces_detected"], 0)
        self.assertIsNone(res["summary"]["total_estimated_kcal"])
        iso = res["detections"][0]
        self.assertTrue(iso["excluded_from_total"])
        self.assertIsNone(iso["estimated_kcal"])
        self.assertEqual(iso["contribution_to_total_kcal"], 0.0)
        self.assertEqual(iso["suppression_reason"], "ISOLATED_AMBIGUOUS_COMPONENT")
        self.assertEqual(iso["validity_status"], "AMBIGUOUS_COMPONENT")

    def test_16_adjacent_gunkan_no_false_subsumption(self):
        """Condition 16: Two adjacent distinct gunkan pieces are not falsely suppressed or subsumed."""
        dets = [
            {"bbox": [50, 50, 150, 150], "class_name": "tobiko_gunkan", "confidence": 0.92},
            {"bbox": [155, 50, 255, 150], "class_name": "corn_mayo_gunkan", "confidence": 0.89},
        ]
        res = self.estimator.estimate_plate(dets, method="B2")
        self.assertEqual(res["summary"]["total_pieces_detected"], 2)
        self.assertEqual(len(res["detections"]), 2)
        # Expected total calories: 52.09 + 68.40 = 120.49
        self.assertAlmostEqual(res["summary"]["total_estimated_kcal"], 120.49, places=2)
        for d in res["detections"]:
            self.assertFalse(d["excluded_from_total"])
            self.assertIsNone(d["suppression_reason"])

    def test_17_nori_mext_energy_density_lock(self):
        """Condition 17: Roasted nori is locked to MEXT 09004 (297 kcal/100g) and tobiko to FDC 175132 (143 kcal)."""
        for cls_name, row in self.estimator.reference_data.items():
            if row["nori_weight_g"] > 0:
                self.assertEqual(row["nori_kcal_100g"], 297.0, msg=f"Nori density not locked in {cls_name}")
                self.assertNotEqual(row["nori_kcal_100g"], 35.0, msg=f"Raw laver 35 kcal incorrectly used in {cls_name}")

        tobiko_row = self.estimator.reference_data["tobiko_gunkan"]
        self.assertEqual(tobiko_row["topping_kcal_100g"], 143.0)
        self.assertEqual(tobiko_row["fdc_id_topping"], "175132")

    def test_18_json_csv_serialization_consistency(self):
        """Condition 18: Exact field consistency between JSON plate estimation and exported CSV rows."""
        import tempfile
        from scripts.evaluation.estimate_calories_baseline import export_results_csv
        import csv

        dets = [
            {"bbox": [50, 50, 150, 150], "class_name": "aburi_salmon_nigiri", "confidence": 0.94},
            {"bbox": [200, 50, 300, 150], "class_name": "tobiko_gunkan", "confidence": 0.85},
            {"bbox": [210, 60, 290, 140], "class_name": "gunkan_nori", "confidence": 0.70},  # Subsumed
        ]
        plate_eval = self.estimator.estimate_plate(dets, method="B2")
        mock_result = [{
            "image_id": "test_plate_001.jpg",
            "image_path": "/fake/path/test_plate_001.jpg",
            "model_checkpoint": "best.pt",
            "baseline_method": "B2",
            "status": "SUCCESS",
            "summary": plate_eval["summary"],
            "detections": plate_eval["detections"],
            "warnings": plate_eval["warnings"],
        }]

        with tempfile.NamedTemporaryFile("w+", suffix=".csv", delete=False) as tmp:
            tmp_path = tmp.name

        try:
            export_results_csv(mock_result, tmp_path)
            with open(tmp_path, "r", encoding="utf-8") as f:
                reader = list(csv.DictReader(f))

            self.assertEqual(len(reader), 3)
            # Row 0: aburi_salmon_nigiri
            self.assertEqual(reader[0]["detected_class"], "aburi_salmon_nigiri")
            self.assertEqual(float(reader[0]["estimated_kcal"]), 55.12)
            self.assertEqual(reader[0]["execution_status"], "SUCCESS")
            self.assertEqual(reader[0]["excluded_from_total"], "False")

            # Row 2: gunkan_nori (subsumed)
            self.assertEqual(reader[2]["detected_class"], "gunkan_nori")
            self.assertEqual(reader[2]["excluded_from_total"], "True")
            self.assertEqual(reader[2]["suppression_reason"], "SUBSUMED_INTO_GUNKAN_DISH")
            self.assertEqual(reader[2]["validity_status"], "AMBIGUOUS_COMPONENT")
        finally:
            Path(tmp_path).unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main()
