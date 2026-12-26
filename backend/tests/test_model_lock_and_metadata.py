#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Phase 1.1 Automated Tests: Checkpoint-Specific Metadata & Strict Model Locking
==============================================================================
Verifies Tasks 1.1.3 & 1.1.4:
- Exact checkpoint-to-metrics mapping for E9-D, E9-C, E9-E, E9-Control, E8
- Unknown checkpoint -> METRICS_NOT_AVAILABLE (no false metrics)
- Missing/corrupted evaluation file -> METRICS_NOT_AVAILABLE
- Checksum mismatch -> CHECKPOINT_EVALUATION_MISMATCH & strict lock RuntimeError
- Missing checkpoint / invalid model ID in strict mode -> RuntimeError
"""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from backend.api.core.config import settings
from backend.api.routers.model import _load_metrics_from_entry, _match_registry_entry


class TestModelRegistryAndStrictLock(unittest.TestCase):
    def test_01_registry_metrics_exact_for_all_models(self):
        expected = {
            "E17_split801505": 0.9456,
            "E14_piece_labels": 0.9557,
            "E12_gunkan_unified": 0.9583,
            "E11_B_hard_negative_200": 0.9683,
            "E10_gunkan_nori_expansion": 0.9695,
            "E9_D_synthetic_expansion": 0.9700,
            "E9_C_augmentation": 0.9747,
            "E9_E_class_balanced": 0.9702,
            "E9_control": 0.9697,
            "E8_unified_21class_v7": 0.9194,
        }
        registry = settings.load_model_registry()["models"]
        for mid, exp_map50 in expected.items():
            entry = registry[mid]
            ckpt = settings.PROJECT_ROOT / entry["checkpoint_path"]
            actual_sha = settings.compute_sha256(ckpt)
            matched_id, matched_entry, status = _match_registry_entry(str(ckpt), actual_sha=actual_sha)
            self.assertEqual(matched_id, mid)
            self.assertEqual(status, "VERIFIED")
            self.assertIsNotNone(matched_entry)
            assert matched_entry is not None
            metrics, m_status = _load_metrics_from_entry(matched_entry)
            self.assertEqual(m_status, "VERIFIED")
            self.assertAlmostEqual(metrics["mAP50"], exp_map50, places=4)

    def test_02_unknown_checkpoint_no_false_metrics(self):
        mid, entry, status = _match_registry_entry("backend/runs/sushi/unknown_exp_99/weights/best.pt")
        self.assertIsNone(mid)
        self.assertIsNone(entry)
        self.assertEqual(status, "METRICS_NOT_AVAILABLE")

    def test_03_checksum_mismatch_detected(self):
        ckpt = settings.PROJECT_ROOT / "backend/runs/sushi/E9_D_synthetic_expansion/weights/best.pt"
        mid, _, status = _match_registry_entry(str(ckpt), actual_sha="0" * 64)
        self.assertEqual(mid, "E9_D_synthetic_expansion")
        self.assertEqual(status, "CHECKPOINT_EVALUATION_MISMATCH")

    def test_04_missing_or_corrupted_eval_file(self):
        m_missing, s_missing = _load_metrics_from_entry({"evaluation_metrics_source": "nonexistent/file.json", "metrics_key": "E9_D"})
        self.assertEqual(m_missing, {})
        self.assertEqual(s_missing, "METRICS_NOT_AVAILABLE")

        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as tf:
            tf.write("{CORRUPTED_JSON")
            tmp_path = Path(tf.name)
        try:
            with patch.object(settings, "PROJECT_ROOT", tmp_path.parent):
                m_corr, s_corr = _load_metrics_from_entry({"evaluation_metrics_source": tmp_path.name, "metrics_key": "E9_D"})
                self.assertEqual(m_corr, {})
                self.assertEqual(s_corr, "METRICS_NOT_AVAILABLE")
        finally:
            tmp_path.unlink(missing_ok=True)

    def test_05_strict_lock_valid_and_failures(self):
        # Valid locked model passes
        res = settings.validate_model_lock()
        self.assertTrue(res["verified"])
        self.assertEqual(res["active_model_id"], "E17_split801505")

        # Invalid model ID fails loudly
        with self.assertRaises(RuntimeError):
            settings.validate_model_lock(active_id_override="NON_EXISTENT_MODEL")

        # Missing checkpoint fails loudly
        with self.assertRaises(RuntimeError):
            settings.validate_model_lock(model_path_override=Path("/tmp/does_not_exist_best.pt"))

        # Checksum mismatch fails loudly
        with tempfile.NamedTemporaryFile("wb", suffix=".pt", delete=False) as tf:
            tf.write(b"tampered_weights")
            tampered = Path(tf.name)
        try:
            with self.assertRaises(RuntimeError):
                settings.validate_model_lock(model_path_override=tampered)
        finally:
            tampered.unlink(missing_ok=True)

        # Explicit rollback to E8 succeeds when both ID and path match registry
        e8_ckpt = settings.PROJECT_ROOT / "backend/runs/sushi/E8_unified_21class_v7/weights/best.pt"
        rb = settings.validate_model_lock(model_path_override=e8_ckpt, active_id_override="E8_unified_21class_v7")
        self.assertTrue(rb["verified"])
        self.assertEqual(rb["active_model_id"], "E8_unified_21class_v7")


if __name__ == "__main__":
    unittest.main()

