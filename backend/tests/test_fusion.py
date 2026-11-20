#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import unittest
from pathlib import Path
from sushi_ai.evaluation.nutrition import load_nutrition_schema
from sushi_ai.evaluation.fusion import run_e4_dual_fusion_inference


class TestFusion(unittest.TestCase):
    def setUp(self):
        schema_file = Path(__file__).resolve().parent.parent / "data" / "schemas" / "nutrition_dataset_schema.csv"
        self.schema = load_nutrition_schema(schema_file)

    def test_e4_dual_fusion_subsumption_and_anti_double_counting(self):
        # 1 dish: private_aburi_salmon_nigiri
        dishes = [
            {
                "class_name": "private_aburi_salmon_nigiri",
                "confidence": 0.90,
                "bbox": [100.0, 100.0, 300.0, 220.0],
            }
        ]
        # 2 toppings: 1 compatible & contained (public_salmon), 1 outside (public_tamagoyaki)
        toppings = [
            {
                "class_name": "public_salmon",
                "confidence": 0.95,
                "bbox": [120.0, 110.0, 280.0, 180.0],
            },
            {
                "class_name": "public_tamagoyaki",
                "confidence": 0.88,
                "bbox": [400.0, 400.0, 500.0, 480.0],
            },
        ]

        result = run_e4_dual_fusion_inference(
            dish_detections=dishes,
            topping_detections=toppings,
            containment_thresh=0.65,
            pixel_ratio=0.35,
            schema=self.schema,
        )

        self.assertEqual(len(result["dishes"]), 1)
        self.assertEqual(result["subsumed_toppings_count"], 1)
        self.assertEqual(result["standalone_toppings_count"], 1)
        self.assertEqual(result["incompatible_overlaps_count"], 0)

        # Check that dish includes verified sub-topping
        sub_tops = result["dishes"][0]["verified_sub_toppings"]
        self.assertEqual(len(sub_tops), 1)
        self.assertEqual(sub_tops[0]["class_name"], "public_salmon")
        self.assertEqual(sub_tops[0]["calorie_action"], "suppressed_subsumed_into_dish")

        # Total kcal should be Dish kcal + Standalone Tamagoyaki kcal (not double counted)
        dish_kcal = result["dishes"][0]["portion"]["kcal"]
        top_kcal = result["toppings"][0]["portion"]["kcal"]
        self.assertAlmostEqual(result["total_kcal"], round(dish_kcal + top_kcal, 2), places=2)


if __name__ == "__main__":
    unittest.main()

