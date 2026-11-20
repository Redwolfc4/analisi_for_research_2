#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import unittest
from pathlib import Path
from sushi_ai.core.config import load_config, parse_simple_yaml, parse_yaml_value, validate_experiment_config


class TestConfigUtils(unittest.TestCase):
    def test_parse_yaml_value(self):
        self.assertEqual(parse_yaml_value("true"), True)
        self.assertEqual(parse_yaml_value("False"), False)
        self.assertIsNone(parse_yaml_value("none"))
        self.assertEqual(parse_yaml_value("123"), 123)
        self.assertEqual(parse_yaml_value("3.14"), 3.14)
        self.assertEqual(parse_yaml_value('"hello world"'), "hello world")
        self.assertEqual(parse_yaml_value("[42, 100, 2026]"), [42, 100, 2026])

    def test_parse_simple_yaml(self):
        sample_yaml = """
        project:
          name: SushiAI
          version: 1.0.0
          active: true
        hardware:
          workers: 2
        """
        parsed = parse_simple_yaml(sample_yaml)
        self.assertIn("project", parsed)
        self.assertEqual(parsed["project"]["name"], "SushiAI")
        self.assertEqual(parsed["project"]["active"], True)
        self.assertEqual(parsed["hardware"]["workers"], 2)

    def test_load_real_config(self):
        cfg_path = Path(__file__).resolve().parent.parent / "configs" / "experiment_config.yaml"
        if cfg_path.exists():
            cfg = load_config(cfg_path)
            self.assertIn("project_meta", cfg)
            self.assertIn("hardware", cfg)
            self.assertIn("experiments", cfg)
            issues = validate_experiment_config(cfg)
            self.assertEqual(issues, [])


if __name__ == "__main__":
    unittest.main()

