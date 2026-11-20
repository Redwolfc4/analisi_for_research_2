#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import unittest
from sushi_ai.training.pipelines import run_e1_pipeline, run_e2_pipeline, run_e3_pipeline
from sushi_ai.evaluation.benchmark import run_evaluation_cli


class TestPipelinesDryRun(unittest.TestCase):
    def test_e1_dry_run(self):
        result = run_e1_pipeline(["--dry-run", "--pilot"])
        self.assertIsNotNone(result)

    def test_e2_dry_run_stage1(self):
        result = run_e2_pipeline(["--dry-run", "--stage", "1", "--pilot"])
        self.assertIsNotNone(result)

    def test_e2_dry_run_stage2(self):
        result = run_e2_pipeline(["--dry-run", "--stage", "2", "--pilot"])
        self.assertIsNotNone(result)

    def test_e3_dry_run(self):
        result = run_e3_pipeline(["--dry-run", "--pilot"])
        self.assertIsNotNone(result)

    def test_evaluation_dry_run(self):
        result = run_evaluation_cli(["--dry-run"])
        self.assertIn("total_kcal", result)


if __name__ == "__main__":
    unittest.main()

