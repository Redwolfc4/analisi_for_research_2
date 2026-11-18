#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unified Command-Line Interface for Sushi AI.
"""

import sys
import argparse
from typing import List, Optional

from sushi_ai.core.runtime import verify_runtime_environment
from sushi_ai.training.pipelines import run_e1_pipeline, run_e2_pipeline, run_e3_pipeline
from sushi_ai.evaluation.benchmark import run_evaluation_cli
from sushi_ai.portion.schema import validate_portion_dataset
from sushi_ai.portion.ingestion import run_sample_ingestion_check


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="sushi_ai",
        description="Sushi AI: Image-Based Sushi Calorie Estimation & Two-Stage Object Detection",
    )
    subparsers = parser.add_subparsers(dest="command", help="Available subcommands")

    # verify
    subparsers.add_parser("verify", help="Verify hardware, PyTorch CUDA, and environment")

    # train-e1
    subparsers.add_parser("train-e1", help="Train E1 Baseline (Private11)")

    # train-e2
    subparsers.add_parser("train-e2", help="Train E2 Transfer Learning (Public10 -> Private11)")

    # train-e3
    subparsers.add_parser("train-e3", help="Train E3 Standalone Ingredient Detector (Public10)")

    # evaluate
    subparsers.add_parser("evaluate", help="Run evaluation & E4 dual fusion")

    # validate-portion
    p_val = subparsers.add_parser("validate-portion", help="Validate SushiPortion-Bench CSV schema")
    p_val.add_argument("--schema", default="data/schemas/sushi_portion_schema.csv", help="Path to schema CSV")
    p_val.add_argument("--tolerance", type=float, default=0.5, help="Mass tolerance (g)")
    p_val.add_argument("--strict", action="store_true", help="Strict validation")
    p_val.add_argument("--allow-empty", action="store_true", help="Allow empty template")

    # check-ingestion
    p_ing = subparsers.add_parser("check-ingestion", help="Run physical sample ingestion quality gate")
    p_ing.add_argument("--csv", default="data/sushiportion_bench_real/FORM_PENGUKURAN_SUSHI_AKTUAL.csv", help="Path to actual CSV")
    p_ing.add_argument("--images-dir", default="data/sushiportion_bench_real/images", help="Images directory")

    return parser


def main(argv: Optional[List[str]] = None) -> None:
    if argv is None:
        argv = sys.argv[1:]

    parser = build_parser()
    if not argv:
        parser.print_help()
        sys.exit(0)

    cmd = argv[0]
    rest_args = argv[1:]

    if cmd == "verify":
        success = verify_runtime_environment()
        sys.exit(0 if success else 1)
    elif cmd == "train-e1":
        run_e1_pipeline(rest_args)
    elif cmd == "train-e2":
        run_e2_pipeline(rest_args)
    elif cmd == "train-e3":
        run_e3_pipeline(rest_args)
    elif cmd == "evaluate":
        run_evaluation_cli(rest_args)
    elif cmd == "validate-portion":
        p_args = parser.parse_args(argv)
        valid, errs, warns = validate_portion_dataset(
            p_args.schema, tolerance_g=p_args.tolerance, strict=p_args.strict, allow_empty=p_args.allow_empty
        )
        if warns:
            for w in warns:
                print(f"[!] Warning: {w}")
        if errs:
            for e in errs:
                print(f"[X] Error: {e}")
            sys.exit(1)
        print("[+] Schema validation passed.")
        sys.exit(0)
    elif cmd == "check-ingestion":
        p_args = parser.parse_args(argv)
        status, errs, warns, stats = run_sample_ingestion_check(p_args.csv, p_args.images_dir)
        print(f"[*] Ingestion Status: {status}")
        if warns:
            for w in warns:
                print(f"[!] Warning: {w}")
        if errs:
            for e in errs:
                print(f"[X] Error: {e}")
            sys.exit(1)
        sys.exit(0)
    elif cmd in ("-h", "--help"):
        parser.print_help()
    else:
        print(f"Unknown subcommand: {cmd}")
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()

