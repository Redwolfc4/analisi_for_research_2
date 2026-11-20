#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Physical Sample Ingestion Quality Gate (CLI)
============================================
Validates newly acquired physical measurements from the laboratory
using the core `sushi_ai.portion.ingestion` module.

Author: Sushi AI Research Team
License: Apache 2.0
"""

import argparse
import sys
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from sushi_ai.portion.ingestion import run_sample_ingestion_check


def main():
    parser = argparse.ArgumentParser(
        description="SushiPortion-Bench Physical Sample Ingestion Quality Gate"
    )
    parser.add_argument(
        "--csv",
        type=str,
        default="data/sushiportion_bench_real/FORM_PENGUKURAN_SUSHI_AKTUAL.csv",
        help="Path to actual measurement CSV form",
    )
    parser.add_argument(
        "--images-dir",
        type=str,
        default="data/sushiportion_bench_real/images",
        help="Path to directory containing real laboratory photos",
    )
    parser.add_argument(
        "--yolo-model",
        type=str,
        default="runs/sushi/E2_stage2_private11/weights/best.pt",
        help="Path to YOLO model checkpoint for visual alignment check (optional)",
    )
    parser.add_argument(
        "--tolerance",
        type=float,
        default=0.5,
        help="Allowed mass reconciliation delta in grams (ASSUMPTION: default 0.5g)",
    )

    args = parser.parse_args()

    print("=" * 70)
    print(" SUSHIPORTION-BENCH PHYSICAL SAMPLE INGESTION CHECK")
    print("=" * 70)
    print(f"Target CSV   : {args.csv}")
    print(f"Images Dir   : {args.images_dir}")
    print(f"Tolerance    : +/- {args.tolerance}g [ASSUMPTION]")
    print(f"YOLO Check   : {args.yolo_model}")
    print("-" * 70)

    status, errors, warnings, stats = run_sample_ingestion_check(
        csv_path=args.csv,
        images_dir=args.images_dir,
        yolo_model_path=args.yolo_model,
        tolerance_g=args.tolerance,
    )

    print(f"Status           : {status}")
    print(f"Total Rows       : {stats['total_rows']}")
    print(f"Unique Portions  : {stats['unique_portions']}")
    print(f"Unique Sessions  : {stats['unique_sessions']}")
    print(f"Verified Images  : {stats['verified_images']}")
    print(f"ArUco Detections : {stats['aruco_detected_count']}")
    print("-" * 70)

    if warnings:
        print(f"\n[!] WARNINGS ({len(warnings)}):")
        for w in warnings:
            print(f"    - {w}")

    if errors:
        print(f"\n[X] CRITICAL ERRORS ({len(errors)}):")
        for e in errors:
            print(f"    - {e}")
        print("\n" + "=" * 70)
        print(" INGESTION GATE: BLOCKED (Corrections Required Before Processing)")
        print("=" * 70)
        sys.exit(1)
    elif status == "EMPTY_TEMPLATE":
        print("\n" + "=" * 70)
        print(" INGESTION GATE: READY (Clean Empty Template Awaiting Laboratory Input)")
        print("=" * 70)
        sys.exit(0)
    else:
        print("\n" + "=" * 70)
        print(f" INGESTION GATE: {status} (Verified Safe For Processing)")
        print("=" * 70)
        sys.exit(0)


if __name__ == "__main__":
    main()
