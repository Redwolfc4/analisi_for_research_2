#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import unittest
from pathlib import Path
from sushi_ai.evaluation.nutrition import estimate_portion_and_calories, load_nutrition_schema


class TestNutrition(unittest.TestCase):
    def setUp(self):
        self.schema_file = Path(__file__).resolve().parent.parent / "data" / "schemas" / "nutrition_dataset_schema.csv"
        self.schema = load_nutrition_schema(self.schema_file)

    def test_schema_loaded(self):
        self.assertGreater(len(self.schema), 15)
        self.assertIn("private_aburi_salmon_nigiri", self.schema)
        self.assertIn("public_salmon", self.schema)

    def test_portion_and_calorie_estimation(self):
        dish = "private_aburi_salmon_nigiri"
        bbox = [100.0, 100.0, 300.0, 220.0]
        ratio = 0.35
        res = estimate_portion_and_calories(dish, bbox, ratio, self.schema)

        self.assertIn("weight_g", res)
        self.assertIn("kcal", res)
        self.assertGreater(res["weight_g"], 0.0)
        self.assertGreater(res["kcal"], 0.0)
        self.assertEqual(res["usda_fdc_id"], self.schema[dish]["usda_fdc_id"])


if __name__ == "__main__":
    unittest.main()

