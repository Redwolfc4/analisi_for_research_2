#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import unittest
from sushi_ai.evaluation.geometry import calculate_containment_ratio, calculate_standard_iou


class TestGeometry(unittest.TestCase):
    def test_standard_iou_identical(self):
        box = [10.0, 10.0, 50.0, 50.0]
        iou = calculate_standard_iou(box, box)
        self.assertAlmostEqual(iou, 1.0, places=4)

    def test_standard_iou_disjoint(self):
        box_a = [0.0, 0.0, 10.0, 10.0]
        box_b = [20.0, 20.0, 30.0, 30.0]
        iou = calculate_standard_iou(box_a, box_b)
        self.assertAlmostEqual(iou, 0.0, places=4)

    def test_containment_ratio_fully_contained(self):
        parent = [0.0, 0.0, 100.0, 100.0]
        child = [20.0, 20.0, 60.0, 60.0]  # Fully inside parent
        ratio = calculate_containment_ratio(child, parent)
        self.assertAlmostEqual(ratio, 1.0, places=4)

    def test_containment_ratio_disjoint(self):
        parent = [0.0, 0.0, 50.0, 50.0]
        child = [60.0, 60.0, 80.0, 80.0]
        ratio = calculate_containment_ratio(child, parent)
        self.assertAlmostEqual(ratio, 0.0, places=4)

    def test_containment_ratio_half_contained(self):
        parent = [0.0, 0.0, 50.0, 100.0]  # width 50, height 100
        child = [25.0, 0.0, 75.0, 100.0]  # width 50, height 100, overlap [25..50] -> 25*100 = 2500 vs 5000 = 0.5
        ratio = calculate_containment_ratio(child, parent)
        self.assertAlmostEqual(ratio, 0.5, places=4)


if __name__ == "__main__":
    unittest.main()

