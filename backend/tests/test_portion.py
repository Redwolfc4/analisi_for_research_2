#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unit Tests for Sushi AI Portion Estimation Module
=================================================
Tests schema validation, ArUco utilities, feature extraction,
regression pipelines, calorie calculations, and ingestion checks.
"""

import os
import unittest
from pathlib import Path
import numpy as np
import pandas as pd

from sushi_ai.portion.schema import (
    REQUIRED_COLUMNS,
    VALID_VIEW_ANGLES,
    EXPECTED_CLASSES,
    parse_float,
    parse_optional_float,
    validate_portion_dataset,
)
from sushi_ai.portion.aruco import (
    detect_aruco_scale,
    inspect_aruco_presence,
)
from sushi_ai.portion.features import (
    extract_crop_descriptors,
    generate_synthetic_features,
)
from sushi_ai.portion.regression import (
    compute_portion_metrics,
    build_regression_pipeline,
    train_and_eval_methods,
)
from sushi_ai.portion.calorie import (
    USDA_KCAL_PER_100G,
    compute_calorie_predictions,
)
from sushi_ai.portion.ingestion import (
    run_sample_ingestion_check,
)


class TestSushiPortionModule(unittest.TestCase):
    def test_schema_constants(self):
        """Verify schema constants contain expected fields."""
        self.assertEqual(len(REQUIRED_COLUMNS), 19)
        self.assertIn("portion_id", REQUIRED_COLUMNS)
        self.assertIn("measured_weight_g", REQUIRED_COLUMNS)
        self.assertIn("top_down_90deg", VALID_VIEW_ANGLES)
        self.assertIn("aburi_salmon_nigiri", EXPECTED_CLASSES)
        self.assertNotIn("salmon_nigiri", EXPECTED_CLASSES)

    def test_parsers(self):
        """Verify robust float parsing."""
        self.assertEqual(parse_float("35.5"), 35.5)
        self.assertEqual(parse_float("", default=10.0), 10.0)
        self.assertEqual(parse_float("invalid", default=0.0), 0.0)

        self.assertEqual(parse_optional_float("42.0"), 42.0)
        self.assertIsNone(parse_optional_float(""))
        self.assertIsNone(parse_optional_float("nan"))
        self.assertIsNone(parse_optional_float(None))

    def test_metrics_calculation(self):
        """Verify MAE, RMSE, MAPE, and Bias calculation."""
        y_true = np.array([30.0, 40.0, 50.0])
        y_pred = np.array([32.0, 38.0, 50.0])
        m = compute_portion_metrics(y_true, y_pred)
        self.assertAlmostEqual(m["mae"], (2.0 + 2.0 + 0.0) / 3.0)
        self.assertAlmostEqual(m["bias"], 0.0)
        self.assertGreater(m["rmse"], 0.0)
        self.assertGreater(m["mape"], 0.0)

    def test_crop_descriptors_empty_and_valid(self):
        """Verify crop descriptor extraction on valid and empty crops."""
        empty_crop = np.zeros((0, 0, 3), dtype=np.uint8)
        desc_empty = extract_crop_descriptors(empty_crop)
        self.assertEqual(desc_empty["crop_mean_r"], 0.0)

        valid_crop = np.full((50, 50, 3), 128, dtype=np.uint8)
        desc_valid = extract_crop_descriptors(valid_crop)
        self.assertAlmostEqual(desc_valid["crop_mean_r"], 128.0)
        self.assertIn("crop_edge_density", desc_valid)

    def test_aruco_lightweight(self):
        """Verify ArUco detection on dummy image."""
        blank_img = np.zeros((200, 200, 3), dtype=np.uint8)
        has_aruco = inspect_aruco_presence(blank_img)
        self.assertFalse(has_aruco)
        detected, scale = detect_aruco_scale(blank_img)
        self.assertFalse(detected)
        self.assertTrue(np.isnan(scale))

    def test_synthetic_feature_generator(self):
        """Verify synthetic feature generator produces compliant schema."""
        mock_meta = [
            {
                "portion_id": "test_p1",
                "session_id": "test_s1",
                "image_id": "test_p1_90deg.jpg",
                "measured_weight_g": "35.0",
                "sushi_class": "salmon_nigiri",
            }
        ]
        feats = generate_synthetic_features(mock_meta)
        self.assertEqual(len(feats), 1)
        self.assertEqual(feats[0]["portion_id"], "test_p1")
        self.assertAlmostEqual(feats[0]["target_weight_g"], 35.0)

    def test_calorie_computation(self):
        """Verify USDA calorie conversion logic."""
        df = pd.DataFrame(
            {
                "sushi_class": ["salmon_nigiri", "tamago_nigiri"],
                "target_weight_g": [35.0, 40.0],
                "target_kcal": [0.0, 0.0],
            }
        )
        pred_weights = np.array([35.0, 40.0])
        df_res, w_m, cal_m, summary = compute_calorie_predictions(df, pred_weights)
        self.assertEqual(len(df_res), 2)
        # salmon density: 142 kcal / 100g -> 35 * 1.42 = 49.7 kcal
        expected_salmon_kcal = 35.0 * 1.42
        self.assertAlmostEqual(df_res.iloc[0]["pred_kcal"], expected_salmon_kcal, places=2)

    def test_ingestion_on_clean_template(self):
        """Verify ingestion check recognizes clean empty template as ready."""
        csv_p = (
            Path("backend/data/sushiportion_bench_real/FORM_PENGUKURAN_SUSHI_AKTUAL.csv")
            if Path("backend/data/sushiportion_bench_real/FORM_PENGUKURAN_SUSHI_AKTUAL.csv").exists()
            else Path("data/sushiportion_bench_real/FORM_PENGUKURAN_SUSHI_AKTUAL.csv")
        )
        img_p = (
            Path("backend/data/sushiportion_bench_real/images")
            if Path("backend/data/sushiportion_bench_real/images").exists()
            else Path("data/sushiportion_bench_real/images")
        )
        status, errors, warnings, stats = run_sample_ingestion_check(
            csv_path=str(csv_p),
            images_dir=str(img_p),
        )
        self.assertEqual(status, "EMPTY_TEMPLATE")
        self.assertEqual(len(errors), 0)


if __name__ == "__main__":
    unittest.main()

