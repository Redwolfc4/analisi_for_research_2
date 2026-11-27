#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Artifact Checksum Verifier & MLOps Manifest Generator
=====================================================
Computes and verifies SHA-256 cryptographic hashes for model weights,
nutrition reference schemas, and experiment configurations.
Ensures scientific reproducibility and tamper detection across environments.
"""

import argparse
import hashlib
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

CRITICAL_ARTIFACTS = {
    "yolov8n_e2_stage2_weights": "runs/sushi/E2_stage2_private11/weights/best.pt",
    "yolov8n_e1_baseline_weights": "runs/sushi/E1_baseline_private11/weights/best.pt",
    "yolov8n_e2_stage1_weights": "runs/sushi/E2_stage1_public10/weights/best.pt",
    "nutrition_reference_schema": "data/schemas/nutrition_dataset_schema.csv",
    "experiment_configuration": "configs/experiment_config.yaml",
}

MANIFEST_PATH = PROJECT_ROOT / "runs" / "sushi" / "artifact_checksums.json"


def compute_sha256(file_path: Path) -> str:
    """Computes SHA-256 hex digest for a given file in chunks."""
    sha256 = hashlib.sha256()
    with open(file_path, "rb") as f:
        while chunk := f.read(65536):
            sha256.update(chunk)
    return sha256.hexdigest()


def generate_manifest() -> dict:
    """Generates a new artifact manifest dictionary."""
    artifacts: dict[str, dict[str, object]] = {}
    manifest = {
        "version": "1.0",
        "description": "Cryptographic integrity manifest for Sushi AI research artifacts",
        "artifacts": artifacts,
    }

    for name, rel_path in CRITICAL_ARTIFACTS.items():
        abs_path = PROJECT_ROOT / rel_path
        if abs_path.exists():
            artifacts[name] = {
                "relative_path": rel_path,
                "sha256": compute_sha256(abs_path),
                "size_bytes": abs_path.stat().st_size,
                "exists": True,
            }
        else:
            artifacts[name] = {
                "relative_path": rel_path,
                "sha256": None,
                "size_bytes": None,
                "exists": False,
            }

    return manifest


def verify_manifest() -> bool:
    """Verifies that all files on disk match the recorded SHA-256 hashes."""
    if not MANIFEST_PATH.exists():
        print(f"[ERROR] Manifest file not found at: {MANIFEST_PATH}")
        print("Run with '--generate' to create the baseline manifest.")
        return False

    with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    all_passed = True
    print("=" * 70)
    print("  SUSHI AI RESEARCH ARTIFACT CHECKSUM VERIFICATION")
    print("=" * 70)

    for name, data in manifest.get("artifacts", {}).items():
        rel_path = data["relative_path"]
        expected_hash = data.get("sha256")
        abs_path = PROJECT_ROOT / rel_path

        if not abs_path.exists():
            print(f"[FAIL] Missing file: {rel_path}")
            all_passed = False
            continue

        actual_hash = compute_sha256(abs_path)
        if actual_hash == expected_hash:
            print(f"[PASS] {name:<30} -> {actual_hash[:16]}... OK")
        else:
            print(f"[FAIL] Hash mismatch for {name}:")
            print(f"       Expected: {expected_hash}")
            print(f"       Actual:   {actual_hash}")
            all_passed = False

    print("=" * 70)
    if all_passed:
        print("[SUCCESS] All critical artifacts verified with zero integrity deviations.")
    else:
        print("[WARNING] Artifact verification detected integrity discrepancies.")
    print("=" * 70)
    return all_passed


def main():
    parser = argparse.ArgumentParser(description="Verify or generate artifact checksums")
    parser.add_argument(
        "--generate",
        action="store_true",
        help="Generate or update the artifact_checksums.json manifest",
    )
    args = parser.parse_args()

    if args.generate:
        manifest = generate_manifest()
        MANIFEST_PATH.parent.mkdir(parents=True, exist_ok=True)
        with open(MANIFEST_PATH, "w", encoding="utf-8") as f:
            json.dump(manifest, f, indent=2)
        print(f"[SUCCESS] Integrity manifest written to: {MANIFEST_PATH}")
        sys.exit(0)
    else:
        success = verify_manifest()
        sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()

