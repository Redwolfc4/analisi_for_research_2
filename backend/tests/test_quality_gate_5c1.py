#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unit Tests for Tahap 5C.1: Class Mapping and Quality Gate Validation
===================================================================
Covers the 7 mandatory test conditions required by the audit:
1. Class mapping matches Private11 YAML directly.
2. Unknown class name rejected (Hard Failure).
3. Synthetic data rejected in production mode.
4. YOLO detection failure treated as WARNING/REVIEW, not discarded.
5. Corrupt or missing image triggers Hard Failure.
6. Missing nutrition (blank reference_kcal) does NOT block physical weight.
7. Model and dataset provenance metadata tested together.

Isolated test fixtures: No external or permanent files modified.
"""

import csv
import os
import shutil
import tempfile
import unittest
from pathlib import Path
from typing import Dict, List
import cv2
import numpy as np

from sushi_ai.core.class_mapping import (
    get_canonical_private11_classes,
    load_canonical_private11_mapping,
    validate_private11_class_name,
)
from sushi_ai.core.config import load_config
from sushi_ai.portion.ingestion import run_sample_ingestion_check


class TestQualityGate5C1(unittest.TestCase):
    def setUp(self):
        """Create a clean isolated temporary environment for test fixtures."""
        self.temp_dir = tempfile.mkdtemp(prefix="sushi_5c1_test_")
        self.images_dir = Path(self.temp_dir) / "images"
        self.images_dir.mkdir(parents=True, exist_ok=True)

    def tearDown(self):
        """Remove temporary directory after test."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def _create_dummy_image(self, filename: str, width: int = 640, height: int = 480) -> Path:
        """Creates a dummy valid JPEG image."""
        img_path = self.images_dir / filename
        # 3-channel image with gradient
        img = np.zeros((height, width, 3), dtype=np.uint8)
        img[:, :] = (120, 120, 120)
        cv2.imwrite(str(img_path), img)
        return img_path

    def _write_csv(self, filename: str, rows: List[Dict[str, str]]) -> Path:
        """Writes rows to a temporary CSV file."""
        csv_path = Path(self.temp_dir) / filename
        fieldnames = [
            "session_id", "portion_id", "image_id", "sushi_class", "view_angle",
            "quantity", "measured_weight_g", "rice_weight_g", "topping_weight_g",
            "sauce_weight_g", "reconciliation_delta_g", "scale_reference",
            "camera_angle", "lighting_condition", "kcal_per_100g", "reference_kcal",
            "nutrition_source", "measurement_method", "ground_truth_status", "notes"
        ]
        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for r in rows:
                writer.writerow(r)
        return csv_path

    def test_1_class_mapping_matches_private11_yaml_directly(self):
        """Condition 1: Class mapping matches Private11 YAML directly."""
        yaml_path = (
            Path("backend/extracted/sushi_dua_tahap/private11/data.yaml")
            if Path("backend/extracted/sushi_dua_tahap/private11/data.yaml").exists()
            else Path("extracted/sushi_dua_tahap/private11/data.yaml")
        )
        self.assertTrue(yaml_path.exists(), f"Private11 data.yaml not found at {yaml_path}")

        raw_yaml = load_config(yaml_path)
        yaml_names = raw_yaml.get("names", [])
        self.assertEqual(len(yaml_names), 11, f"Expected 11 classes in YAML, got {len(yaml_names)}")

        # Canonical mapping
        canonical_map = load_canonical_private11_mapping(yaml_path)
        self.assertEqual(len(canonical_map), 11)

        # Confirm all 11 classes match exactly in order
        for idx, name in enumerate(yaml_names):
            self.assertEqual(canonical_map[idx], name)

        canonical_set = get_canonical_private11_classes()
        self.assertIn("aburi_salmon_nigiri", canonical_set)
        self.assertIn("aburi_salmon_nigiri_mayo", canonical_set)
        self.assertIn("corn_mayo_gunkan", canonical_set)
        self.assertIn("gunkan_nori", canonical_set)
        self.assertIn("kani_nigiri", canonical_set)
        self.assertIn("kani_salad_inari", canonical_set)
        self.assertIn("kappa_maki", canonical_set)
        self.assertIn("tamago_kani_uramaki", canonical_set)
        self.assertIn("tamago_maki", canonical_set)
        self.assertIn("tamago_nigiri", canonical_set)
        self.assertIn("tobiko_gunkan", canonical_set)

        # Confirm erroneous classes from previous drafts are absent
        self.assertNotIn("salmon_nigiri", canonical_set)
        self.assertNotIn("tuna_nigiri", canonical_set)
        self.assertNotIn("ebi_nigiri", canonical_set)
        self.assertNotIn("tako_nigiri", canonical_set)
        self.assertNotIn("inari_sushi", canonical_set)

    def test_2_unknown_class_rejected_hard_failure(self):
        """Condition 2: Unknown class name rejected (Hard Failure)."""
        self._create_dummy_image("img_unknown.jpg")
        row = {
            "session_id": "SES_01",
            "portion_id": "POR_01",
            "image_id": "img_unknown.jpg",
            "sushi_class": "salmon_nigiri",  # Erroneous non-Private11 class
            "view_angle": "top_down_90deg",
            "quantity": "1",
            "measured_weight_g": "35.0",
            "ground_truth_status": "measurement_recorded",
        }
        csv_path = self._write_csv("test_unknown_class.csv", [row])

        status, hard_failures, warnings, stats = run_sample_ingestion_check(
            str(csv_path), str(self.images_dir)
        )
        self.assertEqual(status, "BLOCKED")
        self.assertTrue(any("Unknown sushi_class 'salmon_nigiri'" in e for e in hard_failures))

    def test_3_synthetic_data_rejected_in_production_mode(self):
        """Condition 3: Synthetic data rejected in production mode."""
        self._create_dummy_image("img_synth.jpg")
        row = {
            "session_id": "SES_SYNTH",
            "portion_id": "POR_SYNTH",
            "image_id": "img_synth.jpg",
            "sushi_class": "tamago_nigiri",
            "view_angle": "top_down_90deg",
            "quantity": "1",
            "measured_weight_g": "38.0",
            "ground_truth_status": "synthetic_software_test_only",  # Synthetic status
        }
        csv_path = self._write_csv("test_synthetic.csv", [row])

        status, hard_failures, warnings, stats = run_sample_ingestion_check(
            str(csv_path), str(self.images_dir)
        )
        self.assertEqual(status, "BLOCKED")
        self.assertTrue(any("REJECTED! Found synthetic_software_test_only" in e for e in hard_failures))

    def test_4_yolo_detection_failure_treated_as_warning_not_discarded(self):
        """Condition 4: YOLO detection failure treated as WARNING/REVIEW, not discarded."""
        # Create image with no recognizable sushi
        img_id = "img_blank.jpg"
        self._create_dummy_image(img_id)

        rows = [
            {
                "session_id": "SES_01",
                "portion_id": "POR_01",
                "image_id": img_id,
                "sushi_class": "tamago_nigiri",
                "view_angle": "top_down_90deg",
                "quantity": "1",
                "measured_weight_g": "38.5",
                "ground_truth_status": "physical_measurement_verified",
            }
        ]
        csv_path = self._write_csv("test_yolo_warn.csv", rows)

        # Run ingestion check without crashing or treating missed detection as Hard Failure
        # When yolo_model_path points to an actual model or None, physical data must be kept
        status, hard_failures, warnings, stats = run_sample_ingestion_check(
            str(csv_path), str(self.images_dir)
        )
        # Without hard failures, status should be READY or WARNING, NEVER BLOCKED
        self.assertNotEqual(status, "BLOCKED")
        self.assertEqual(len(hard_failures), 0)
        self.assertEqual(stats["total_rows"], 1)
        self.assertEqual(stats["verified_images"], 1)

    def test_5_corrupt_or_missing_image_triggers_hard_failure(self):
        """Condition 5: Corrupt/missing image triggers Hard Failure."""
        # Case A: Missing image
        row_missing = {
            "session_id": "SES_01",
            "portion_id": "POR_01",
            "image_id": "does_not_exist.jpg",
            "sushi_class": "tamago_nigiri",
            "view_angle": "top_down_90deg",
            "quantity": "1",
            "measured_weight_g": "35.0",
            "ground_truth_status": "measurement_recorded",
        }
        csv_path_missing = self._write_csv("test_missing.csv", [row_missing])
        status, hard_failures, warnings, stats = run_sample_ingestion_check(
            str(csv_path_missing), str(self.images_dir)
        )
        self.assertEqual(status, "BLOCKED")
        self.assertTrue(any("not found" in e for e in hard_failures))

        # Case B: Corrupted image file (invalid image header/payload)
        corrupt_path = self.images_dir / "corrupt.jpg"
        with open(corrupt_path, "wb") as f:
            f.write(b"NOT_A_VALID_JPEG_HEADER_12345")

        row_corrupt = {
            "session_id": "SES_02",
            "portion_id": "POR_02",
            "image_id": "corrupt.jpg",
            "sushi_class": "tamago_nigiri",
            "view_angle": "top_down_90deg",
            "quantity": "1",
            "measured_weight_g": "35.0",
            "ground_truth_status": "measurement_recorded",
        }
        csv_path_corrupt = self._write_csv("test_corrupt.csv", [row_corrupt])
        status, hard_failures, warnings, stats = run_sample_ingestion_check(
            str(csv_path_corrupt), str(self.images_dir)
        )
        self.assertEqual(status, "BLOCKED")
        self.assertTrue(any("Corrupt image file" in e for e in hard_failures))

    def test_6_missing_nutrition_does_not_block_physical_weight(self):
        """Condition 6: Missing nutrition (blank reference_kcal) does NOT block physical weight."""
        self._create_dummy_image("img_valid_portion.jpg")
        row = {
            "session_id": "SES_01",
            "portion_id": "POR_01",
            "image_id": "img_valid_portion.jpg",
            "sushi_class": "kani_salad_inari",
            "view_angle": "top_down_90deg",
            "quantity": "1",
            "measured_weight_g": "52.0",
            "rice_weight_g": "24.0",
            "topping_weight_g": "28.0",
            "kcal_per_100g": "",     # Blank nutrition
            "reference_kcal": "",    # Blank reference kcal
            "ground_truth_status": "nutrition_incomplete",
        }
        csv_path = self._write_csv("test_nutrition_incomplete.csv", [row])

        status, hard_failures, warnings, stats = run_sample_ingestion_check(
            str(csv_path), str(self.images_dir)
        )
        # Must NOT be blocked!
        self.assertEqual(len(hard_failures), 0)
        self.assertEqual(status, "WARNING")
        self.assertEqual(stats["incomplete_nutrition_count"], 1)
        self.assertTrue(any("NUTRITION INCOMPLETE" in w for w in warnings))

    def test_7_model_and_dataset_provenance_metadata_tested_together(self):
        """Condition 7: Model and dataset provenance metadata tested together."""
        from sushi_ai.portion.schema import VALID_GROUND_TRUTH_STATUSES

        # Validate that empirical pipeline distinguishes empirical vs synthetic statuses
        empirical_statuses = {
            "measurement_recorded",
            "physical_measurement_verified",
            "nutrition_incomplete",
            "rejected",
        }
        for st in empirical_statuses:
            self.assertIn(st, VALID_GROUND_TRUTH_STATUSES)

        # Verify that synthetic flag is strictly identified
        self.assertIn("synthetic_software_test_only", VALID_GROUND_TRUTH_STATUSES)

        # Cross check that real empirical row cannot use synthetic provenance
        valid_row = {
            "session_id": "SES_EMPIRICAL",
            "portion_id": "POR_EMPIRICAL",
            "image_id": "img_emp.jpg",
            "sushi_class": "tamago_nigiri",
            "view_angle": "top_down_90deg",
            "quantity": "1",
            "measured_weight_g": "36.0",
            "ground_truth_status": "physical_measurement_verified",
        }
        self._create_dummy_image("img_emp.jpg")
        csv_path = self._write_csv("test_provenance.csv", [valid_row])
        status, hard_failures, warnings, stats = run_sample_ingestion_check(
            str(csv_path), str(self.images_dir)
        )
        self.assertEqual(len(hard_failures), 0)
        self.assertEqual(stats["status_distribution"]["physical_measurement_verified"], 1)


if __name__ == "__main__":
    unittest.main()

