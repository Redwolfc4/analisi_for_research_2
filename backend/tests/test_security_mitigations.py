#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Security Audit Mitigation Tests
===============================
Verifies CODE-01 through CODE-06 mitigations from SECURITY_AUDIT_REPORT.md.
"""

import asyncio
import io
import unittest
from unittest.mock import MagicMock, patch

from fastapi import FastAPI
from fastapi.testclient import TestClient
from PIL import Image

from backend.api.core.config import Settings, settings
from backend.api.core.errors import setup_exception_handlers
from backend.api.main import app, create_app
from backend.api.routers import inference as inference_router


def _make_png_bytes(width: int = 32, height: int = 32) -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", (width, height), color=(200, 120, 80)).save(buf, format="PNG")
    return buf.getvalue()


class TestSecurityMitigations(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app, raise_server_exceptions=False)

    def setUp(self):
        inference_router._rate_limiter.reset()

    def test_code01_error_handler_hides_details_when_not_debug(self):
        test_app = FastAPI()
        setup_exception_handlers(test_app)

        @test_app.get("/boom")
        async def boom():
            raise RuntimeError("/secret/internal/path/db.sqlite failed")

        client = TestClient(test_app, raise_server_exceptions=False)
        with patch.object(settings, "DEBUG", False):
            resp = client.get("/boom")
        self.assertEqual(resp.status_code, 500)
        body = resp.json()
        self.assertEqual(body["error"]["code"], "INTERNAL_SERVER_ERROR")
        self.assertIsNone(body["error"]["details"])
        self.assertNotIn("/secret/internal/path", resp.text)

        with patch.object(settings, "DEBUG", True):
            resp_debug = client.get("/boom")
        self.assertEqual(resp_debug.status_code, 500)
        self.assertEqual(resp_debug.json()["error"]["details"]["type"], "RuntimeError")

    def test_code02_chunked_upload_size_limit_413(self):
        png_bytes = _make_png_bytes(64, 64)
        with patch.object(settings, "MAX_UPLOAD_SIZE_BYTES", 100), patch.object(
            inference_router, "_UPLOAD_CHUNK_SIZE", 64
        ):
            resp = self.client.post(
                "/api/v1/inference/analyze",
                files={"image": ("large.png", io.BytesIO(png_bytes), "image/png")},
            )
        self.assertEqual(resp.status_code, 413)
        self.assertEqual(resp.json()["error"]["code"], "PAYLOAD_TOO_LARGE")

    def test_code02_magic_bytes_validation(self):
        fake_png = io.BytesIO(b"MZ\x90\x00not_a_real_png_payload")
        resp = self.client.post(
            "/api/v1/inference/analyze",
            files={"image": ("fake.png", fake_png, "image/png")},
        )
        self.assertEqual(resp.status_code, 422)
        self.assertEqual(resp.json()["error"]["code"], "VALIDATION_OR_DECODE_ERROR")

    def test_code02_image_dimension_limit_prevents_bomb(self):
        png_bytes = _make_png_bytes(128, 128)
        with patch.object(settings, "MAX_IMAGE_DIMENSION", 64):
            resp = self.client.post(
                "/api/v1/inference/analyze",
                files={"image": ("huge.png", io.BytesIO(png_bytes), "image/png")},
            )
        self.assertEqual(resp.status_code, 422)
        self.assertIn("exceed maximum allowed limits", resp.json()["error"]["message"])

    def test_code02_filename_sanitized(self):
        png_bytes = _make_png_bytes(32, 32)
        mock_yolo = MagicMock()
        mock_yolo.checkpoint_sha256 = "abc123"
        mock_yolo.predict.return_value = ([], 1.5, {"scale_factor": 1.0, "is_auto_adapted": False, "strategy": "direct"})

        with patch.object(inference_router.YoloInferenceService, "get_instance", return_value=mock_yolo):
            resp = self.client.post(
                "/api/v1/inference/analyze",
                files={"image": ("..\\..\\<script>alert(1)</script>plate.png", io.BytesIO(png_bytes), "image/png")},
            )
        self.assertEqual(resp.status_code, 200)
        returned_name = resp.json()["image_metadata"]["filename"]
        self.assertNotIn("<", returned_name)
        self.assertNotIn(">", returned_name)
        self.assertNotIn("..", returned_name)
        self.assertNotIn("\\", returned_name)
        self.assertTrue(returned_name.endswith("plate.png"))

    def test_code03_docs_disabled_in_production_and_api_key_enforced(self):
        with patch.object(settings, "ENV", "production"):
            prod_app = create_app()
        prod_client = TestClient(prod_app, raise_server_exceptions=False)
        self.assertEqual(prod_client.get("/docs").status_code, 404)
        self.assertEqual(prod_client.get("/redoc").status_code, 404)

        self.assertIsInstance(inference_router._inference_semaphore, asyncio.Semaphore)

        with patch.object(settings, "API_KEY", "secret-test-key"):
            resp_no_key = self.client.post(
                "/api/v1/inference/analyze",
                files={"image": ("a.png", io.BytesIO(_make_png_bytes()), "image/png")},
            )
            self.assertEqual(resp_no_key.status_code, 401)
            self.assertEqual(resp_no_key.json()["error"]["code"], "UNAUTHORIZED")

            resp_bad_key = self.client.post(
                "/api/v1/inference/analyze",
                headers={"X-API-Key": "wrong-key"},
                files={"image": ("a.png", io.BytesIO(_make_png_bytes()), "image/png")},
            )
            self.assertEqual(resp_bad_key.status_code, 401)

    def test_code03_rate_limiter_enforced_with_429(self):
        with patch.object(settings, "RATE_LIMIT_ENABLED", True), patch.object(
            settings, "RATE_LIMIT_REQUESTS", 2
        ), patch.object(settings, "RATE_LIMIT_WINDOW_SECONDS", 60):
            # First two requests reach validation (400 on .txt) and consume quota
            for _ in range(2):
                resp = self.client.post(
                    "/api/v1/inference/analyze",
                    files={"image": ("bad.txt", io.BytesIO(b"x"), "text/plain")},
                )
                self.assertEqual(resp.status_code, 400)

            # Third request is rate-limited with 429 + Retry-After
            resp_limited = self.client.post(
                "/api/v1/inference/analyze",
                files={"image": ("bad.txt", io.BytesIO(b"x"), "text/plain")},
            )
            self.assertEqual(resp_limited.status_code, 429)
            self.assertEqual(resp_limited.json()["error"]["code"], "RATE_LIMIT_EXCEEDED")
            self.assertIn("Retry-After", resp_limited.headers)

    def test_code04_and_code05_config_defaults_and_security_headers(self):
        with patch.dict("os.environ", {}, clear=True):
            fresh = Settings()
            self.assertEqual(fresh.HOST, "127.0.0.1")
            self.assertFalse(fresh.CORS_ALLOW_CREDENTIALS)
            self.assertEqual(fresh.CORS_ALLOW_HEADERS, ["Content-Type", "Authorization", "X-API-Key"])

        resp = self.client.get("/api/v1/health")
        self.assertEqual(resp.headers.get("X-Content-Type-Options"), "nosniff")
        self.assertEqual(resp.headers.get("X-Frame-Options"), "DENY")
        self.assertEqual(resp.headers.get("Referrer-Policy"), "strict-origin-when-cross-origin")
        self.assertEqual(resp.headers.get("X-Permitted-Cross-Domain-Policies"), "none")
        self.assertEqual(resp.headers.get("Permissions-Policy"), "microphone=(), geolocation=()")
        self.assertEqual(resp.headers.get("Cache-Control"), "no-store")
        self.assertEqual(resp.headers.get("Content-Security-Policy"), "default-src 'none'; frame-ancestors 'none'")

    def test_code06_non_dev_requires_strict_model_lock(self):
        with patch.object(settings, "ENV", "production"), patch.object(settings, "MODEL_LOCK_MODE", "permissive"):
            with self.assertRaises(RuntimeError):
                settings.validate_model_lock()


if __name__ == "__main__":
    unittest.main()

