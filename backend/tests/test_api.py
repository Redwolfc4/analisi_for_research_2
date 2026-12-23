#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sushi AI FastAPI Integration & Contract Tests (Tahap 5G Sprint 1)
=================================================================
Automated test suite verifying API endpoints, Pydantic schemas,
YOLO E2 model integration, baseline calorie consistency, and error handling.
"""

import io
import unittest
from pathlib import Path
from fastapi.testclient import TestClient

from backend.api.main import app

BACKEND_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = Path(__file__).resolve().parents[2]

_rel_img = "extracted/sushi_dua_tahap/private11/test/images/private__WIN_20260701_13_58_36_Pro_0344_jpg.rf.08ad30a796eee349efa1308af0a97cae.jpg"
TEST_IMAGE_PATH = (
    BACKEND_DIR / _rel_img if (BACKEND_DIR / _rel_img).exists()
    else PROJECT_ROOT / _rel_img
)


class TestSushiAiApi(unittest.TestCase):
    """Integration and contract test suite for Sushi AI Backend."""

    @classmethod
    def setUpClass(cls):
        """Initializes TestClient using lifespan context."""
        cls.client = TestClient(app)

    def test_01_root_endpoint(self):
        """Verify GET / supports both HTML Developer Portal and JSON content negotiation."""
        # Programmatic JSON client
        response_json = self.client.get("/", headers={"Accept": "application/json"})
        self.assertEqual(response_json.status_code, 200)
        data = response_json.json()
        self.assertEqual(data["status"], "ONLINE")
        self.assertIn("/api/v1/health", data["endpoints"]["health"])
        self.assertIn("/api/v1/inference/analyze", data["endpoints"]["inference_analyze"])

        # Browser HTML portal
        response_html = self.client.get("/", headers={"Accept": "text/html"})
        self.assertEqual(response_html.status_code, 200)
        self.assertIn("text/html", response_html.headers.get("content-type", ""))
        self.assertIn("Sushi AI Vision Platform", response_html.text)

    def test_02_health_endpoint(self):
        """Verify GET /api/v1/health returns healthy status and loaded engine."""
        response = self.client.get("/api/v1/health")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["status"], "HEALTHY")
        self.assertEqual(data["engine_status"], "READY")
        self.assertTrue(data["model_loaded"])
        self.assertIn("device", data)
        self.assertIn("timestamp", data)

    def test_03_model_info_endpoint(self):
        """Verify GET /api/v1/model/info returns SOTA model metadata and canonical classes."""
        response = self.client.get("/api/v1/model/info")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["target_classes_count"], 18)
        self.assertEqual(len(data["canonical_classes"]), 18)
        self.assertIn("aburi_salmon_nigiri", data["canonical_classes"])
        self.assertIn("gunkan_nori", data["canonical_classes"])
        self.assertFalse(any(c.startswith("reserved_") for c in data["canonical_classes"]))
        self.assertGreater(data["performance_metrics"]["mAP50"], 0.90)

    def test_04_inference_analyze_success(self):
        """Verify POST /api/v1/inference/analyze produces valid detections and calorie estimates."""
        if not TEST_IMAGE_PATH.exists():
            self.skipTest(f"Test image not found at: {TEST_IMAGE_PATH}")

        with open(TEST_IMAGE_PATH, "rb") as f:
            file_bytes = f.read()

        response = self.client.post(
            "/api/v1/inference/analyze",
            files={"image": ("plate.jpg", file_bytes, "image/jpeg")},
            data={
                "conf_thresh": 0.25,
                "iou_thresh": 0.50,
                "containment_thresh": 0.40,
                "baseline_method": "B2",
            },
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()

        # 1. Summary validation
        summary = data["summary"]
        self.assertIn(summary["total_pieces_detected"], [7, 8])
        self.assertGreater(summary["total_estimated_weight_g"], 150.0)
        self.assertGreater(summary["total_estimated_kcal"], 200.0)
        self.assertEqual(summary["execution_status"], "SUCCESS")
        self.assertEqual(summary["estimate_type"], "RECIPE_DERIVED_PROXY")
        self.assertEqual(
            summary["empirical_validation_status"],
            "NOT_VALIDATED_AGAINST_PHYSICAL_GROUND_TRUTH",
        )

        # 2. Baseline comparison validation
        baseline_comp = data["baseline_comparison"]
        self.assertGreater(baseline_comp["b1_composite_total_kcal"], 200.0)
        self.assertGreater(baseline_comp["b2_deconstructed_total_kcal"], 200.0)
        self.assertEqual(baseline_comp["b1_status"], "DERIVED_FROM_B2")
        self.assertIn(baseline_comp["b0_coverage_pieces"], {f"0/{n}" for n in range(1, 20)})

        # 3. Detections list validation
        detections = data["detections"]
        self.assertIn(len(detections), [7, 8])
        for det in detections:
            # STRICT GUARDRAIL: actual_weight_g must be null
            self.assertIsNone(det["actual_weight_g"])
            self.assertIsNotNone(det["estimated_kcal"])
            self.assertGreater(det["detection_confidence"], 0.25)
            self.assertEqual(len(det["bbox"]), 4)
            self.assertIsNotNone(det["components_breakdown"])

    def test_05_inference_b0_method_handling(self):
        """Verify baseline B0 properly reports incomplete coverage on missing survey classes."""
        if not TEST_IMAGE_PATH.exists():
            self.skipTest(f"Test image not found at: {TEST_IMAGE_PATH}")

        with open(TEST_IMAGE_PATH, "rb") as f:
            file_bytes = f.read()

        response = self.client.post(
            "/api/v1/inference/analyze",
            files={"image": ("plate.jpg", file_bytes, "image/jpeg")},
            data={"baseline_method": "B0"},
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn(data["baseline_comparison"]["b0_coverage_pieces"], {f"0/{n}" for n in range(1, 20)})
        self.assertEqual(data["baseline_comparison"]["b0_status"], "INCOMPLETE_PLATE_COVERAGE")
        self.assertEqual(data["baseline_comparison"]["b0_status"], "INCOMPLETE_PLATE_COVERAGE")

    def test_06_unsupported_file_extension_error(self):
        """Verify uploading an unsupported file format returns 400 Bad Request."""
        dummy_file = io.BytesIO(b"dummy text content")
        response = self.client.post(
            "/api/v1/inference/analyze",
            files={"image": ("document.txt", dummy_file, "text/plain")},
        )
        self.assertEqual(response.status_code, 400)
        data = response.json()
        self.assertEqual(data["status"], "ERROR")
        self.assertEqual(data["error"]["code"], "BAD_REQUEST")
        self.assertIn("Unsupported image extension", data["error"]["message"])

    def test_07_corrupted_image_error(self):
        """Verify uploading a corrupted image returns 422 Unprocessable Entity."""
        corrupted_bytes = io.BytesIO(b"not an actual jpeg image data header")
        response = self.client.post(
            "/api/v1/inference/analyze",
            files={"image": ("corrupted.jpg", corrupted_bytes, "image/jpeg")},
        )
        self.assertEqual(response.status_code, 422)
        data = response.json()
        self.assertEqual(data["status"], "ERROR")
        self.assertEqual(data["error"]["code"], "VALIDATION_OR_DECODE_ERROR")
        self.assertIn("Failed to decode image file", data["error"]["message"])

    def test_08_parameter_validation_error(self):
        """Verify out-of-bounds parameters return 422 Validation Error."""
        if not TEST_IMAGE_PATH.exists():
            self.skipTest(f"Test image not found at: {TEST_IMAGE_PATH}")

        with open(TEST_IMAGE_PATH, "rb") as f:
            file_bytes = f.read()

        response = self.client.post(
            "/api/v1/inference/analyze",
            files={"image": ("plate.jpg", file_bytes, "image/jpeg")},
            data={"conf_thresh": 2.5},  # Invalid: must be <= 0.99
        )
        self.assertEqual(response.status_code, 422)


if __name__ == "__main__":
    unittest.main()

