#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Rules for the merged gunkan_nori class: base energy only, a visible note, and no retired classes."""
import csv
import unittest

from backend.api.core.config import settings
from backend.machine_learning.calorie_service import CalorieEstimationService


def _get(o, k):
    return o.get(k) if isinstance(o, dict) else getattr(o, k)


def _plate(*names):
    dets = [dict(bbox=[60 * i, 0, 60 * i + 50, 50], class_id=i, class_name=n, confidence=0.9) for i, n in enumerate(names)]
    return CalorieEstimationService.get_instance().process_plate(raw_detections=dets, method="B2", iou_thresh=0.55, containment_thresh=0.40)


class TestGunkanEnergyScope(unittest.TestCase):
    def test_gunkan_uses_base_energy(self):
        det = _plate("gunkan_nori")["detections"][0]
        self.assertAlmostEqual(_get(det, "estimated_kcal"), 33.61, places=2)
        self.assertEqual(_get(det, "energy_scope"), "BASE_WITHOUT_TOPPING")

    def test_other_classes_use_complete_recipe(self):
        det = _plate("kappa_maki")["detections"][0]
        self.assertAlmostEqual(_get(det, "estimated_kcal"), 19.32, places=2)
        self.assertEqual(_get(det, "energy_scope"), "COMPLETE_RECIPE")

    def test_note_only_when_gunkan_present(self):
        text = lambda p: str(p["warnings"]).lower()
        self.assertIn("topping", text(_plate("gunkan_nori", "kappa_maki")))
        self.assertNotIn("topping", text(_plate("kappa_maki")))

    def test_reference_table_has_18_active_classes(self):
        rows = list(csv.DictReader(open(settings.SCHEMA_PATH, encoding="utf-8")))
        self.assertEqual(len(rows), 18)
        self.assertFalse({"capelin_roe_gunkan", "corn_mayo_gunkan", "tobiko_gunkan"} & {r["canonical_class"] for r in rows})
        self.assertEqual([r["canonical_class"] for r in rows if r["energy_scope"] == "BASE_WITHOUT_TOPPING"], ["gunkan_nori"])


if __name__ == "__main__":
    unittest.main()
