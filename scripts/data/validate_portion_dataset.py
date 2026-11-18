#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SushiPortion-Bench Dataset Validation Script (CLI)
=================================================
Validates CSV schema format, mass conservation, relational integrity,
and numeric bounds using the core `sushi_ai.portion` package.

Author: Sushi AI Research Team
License: Apache 2.0
"""

import argparse
import sys
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from sushi_ai.portion.schema import validate_portion_dataset


def main():
    parser = argparse.ArgumentParser(
        description="Validate SushiPortion-Bench Dataset CSV and Schema Integrity"
    )
    parser.add_argument(
        "--schema",
        type=str,
        default="data/schemas/sushi_portion_schema.csv",
        help="Path to CSV dataset file to validate",
    )
    parser.add_argument(
        "--images-dir",
        type=str,
        default=None,
        help="Path to directory containing corresponding image files",
    )
    parser.add_argument(
        "--tolerance",
        type=float,
        default=0.5,
        help="Allowed mass reconciliation discrepancy in grams (default: 0.5g)",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Treat warnings as fatal errors",
    )
    parser.add_argument(
        "--allow-empty",
        action="store_true",
        help="Permit empty template CSV with 0 data rows as valid",
    )

    args = parser.parse_args()

    print("=" * 70)
    print(" SUSHIPORTION-BENCH INTEGRITY & SCHEMA VALIDATION")
    print("=" * 70)
    print(f"Target CSV : {args.schema}")
    if args.images_dir:
        print(f"Images Dir : {args.images_dir}")
    print(f"Tolerance  : +/- {args.tolerance}g")
    print(f"Strict     : {args.strict}")
    print(f"Allow Empty: {args.allow_empty}")
    print("-" * 70)

    is_valid, errors, warnings = validate_portion_dataset(
        csv_path=args.schema,
        images_dir=args.images_dir,
        tolerance_g=args.tolerance,
        strict=args.strict,
        allow_empty=args.allow_empty,
    )

    if warnings:
        print(f"\n[!] WARNINGS ({len(warnings)}):")
        for w in warnings:
            print(f"    - {w}")

    if errors:
        print(f"\n[X] ERRORS ({len(errors)}):")
        for e in errors:
            print(f"    - {e}")
        print("\n" + "=" * 70)
        print(" RESULT: FAILED SCHEMA / INTEGRITY AUDIT")
        print("=" * 70)
        sys.exit(1)
    else:
        print("\n" + "=" * 70)
        print(" RESULT: PASSED (SCHEMA & INTEGRITY VERIFIED)")
        print("=" * 70)
        sys.exit(0)


if __name__ == "__main__":
    main()
