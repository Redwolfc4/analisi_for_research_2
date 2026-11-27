#!/usr/bin/env python3
"""
Independent test-set evaluation script for YOLOv8 sushi calorie estimation models.
NO retraining, NO threshold tuning, NO checkpoint selection.
"""

import sys
import os
import json
import csv
from pathlib import Path

# WORKSPACE ROOT
WORKSPACE = Path("/run/media/salahudin/New Volume1/github/analisi_for_research_2/backend")

EXPERIMENTS = [
    {
        "name": "E1_test_private11",
        "checkpoint": WORKSPACE / "runs/sushi/E1_full_private11/weights/best.pt",
        "data_yaml": WORKSPACE / "extracted/sushi_dua_tahap/private11/data.yaml",
        "split": "test",
        "project": str(WORKSPACE / "runs/sushi"),
        "description": "E1 Baseline on Private11 test set",
    },
    {
        "name": "E2_stage2_test_private11",
        "checkpoint": WORKSPACE / "runs/sushi/E2_stage2_private11/weights/best.pt",
        "data_yaml": WORKSPACE / "extracted/sushi_dua_tahap/private11/data.yaml",
        "split": "test",
        "project": str(WORKSPACE / "runs/sushi"),
        "description": "E2 Stage2 Transfer Learning on Private11 test set",
    },
    {
        "name": "E2_stage1_test_public10",
        "checkpoint": WORKSPACE / "runs/sushi/E2_stage1_public10/weights/best.pt",
        "data_yaml": WORKSPACE / "extracted/sushi_dua_tahap/public10/data.yaml",
        "split": "test",
        "project": str(WORKSPACE / "runs/sushi"),
        "description": "E2 Stage1 on Public10 test set",
    },
]

def check_device():
    try:
        import torch
        if torch.cuda.is_available():
            print(f"[GPU] CUDA available: {torch.cuda.get_device_name(0)}")
            print(f"[GPU] Memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.1f} GB")
            return "0"
        else:
            print("[CPU] No CUDA, falling back to CPU")
            return "cpu"
    except Exception as e:
        print(f"[WARN] torch check failed: {e}, using CPU")
        return "cpu"

def run_eval(exp, device):
    from ultralytics import YOLO

    print(f"\n{'='*60}")
    print(f"EXPERIMENT: {exp['description']}")
    print(f"Checkpoint : {exp['checkpoint']}")
    print(f"Data YAML  : {exp['data_yaml']}")
    print(f"Split      : {exp['split']}")
    print(f"Save dir   : {exp['project']}/{exp['name']}")
    print(f"Device     : {device}")
    print(f"{'='*60}")

    # Verify files exist
    if not exp["checkpoint"].exists():
        return {"status": "FAIL", "error": f"Checkpoint not found: {exp['checkpoint']}"}
    if not exp["data_yaml"].exists():
        return {"status": "FAIL", "error": f"data.yaml not found: {exp['data_yaml']}"}

    try:
        model = YOLO(str(exp["checkpoint"]))
        results = model.val(
            data=str(exp["data_yaml"]),
            split=exp["split"],
            save_json=True,
            plots=True,
            project=exp["project"],
            name=exp["name"],
            exist_ok=True,
            device=device,
            verbose=True,
        )

        # Extract metrics
        metrics = results.results_dict if hasattr(results, "results_dict") else {}

        # mAP50, mAP50-95
        map50 = getattr(results.box, "map50", None)
        map50_95 = getattr(results.box, "map", None)
        precision = getattr(results.box, "mp", None)   # mean precision
        recall = getattr(results.box, "mr", None)       # mean recall

        # Per-class metrics
        per_class = {}
        try:
            names = results.names  # dict {idx: name}
            ap50_per_class = results.box.ap50  # numpy array
            ap_per_class = results.box.ap      # numpy array
            p_per_class = results.box.p        # per-class precision
            r_per_class = results.box.r        # per-class recall

            for i, cls_name in names.items():
                per_class[cls_name] = {
                    "AP50": float(ap50_per_class[i]) if i < len(ap50_per_class) else None,
                    "AP50-95": float(ap_per_class[i]) if i < len(ap_per_class) else None,
                    "Precision": float(p_per_class[i]) if i < len(p_per_class) else None,
                    "Recall": float(r_per_class[i]) if i < len(r_per_class) else None,
                }
        except Exception as e:
            print(f"[WARN] Could not extract per-class metrics: {e}")

        save_dir = Path(exp["project"]) / exp["name"]
        artifact_paths = {
            "confusion_matrix": str(save_dir / "confusion_matrix.png"),
            "PR_curve": str(save_dir / "BoxPR_curve.png"),
            "F1_curve": str(save_dir / "BoxF1_curve.png"),
            "results_csv": str(save_dir / "results.csv"),
        }

        # Verify artifacts
        for k, p in artifact_paths.items():
            exists = Path(p).exists()
            print(f"[ARTIFACT] {k}: {'OK' if exists else 'MISSING'} -> {p}")

        return {
            "status": "SUCCESS",
            "mAP50": float(map50) if map50 is not None else None,
            "mAP50_95": float(map50_95) if map50_95 is not None else None,
            "Precision": float(precision) if precision is not None else None,
            "Recall": float(recall) if recall is not None else None,
            "per_class": per_class,
            "artifacts": artifact_paths,
            "save_dir": str(save_dir),
        }

    except Exception as e:
        import traceback
        return {
            "status": "FAIL",
            "error": str(e),
            "traceback": traceback.format_exc(),
        }


def main():
    print("=== YOLOv8 Independent Test Set Evaluation ===")
    print(f"Python: {sys.version}")

    device = check_device()

    all_results = {}
    for exp in EXPERIMENTS:
        result = run_eval(exp, device)
        all_results[exp["name"]] = {**result, "description": exp["description"]}

    # Save summary JSON
    summary_path = WORKSPACE / "runs/sushi/eval_summary.json"
    with open(summary_path, "w") as f:
        json.dump(all_results, f, indent=2)
    print(f"\n[SAVED] Summary -> {summary_path}")

    # Print final summary
    print("\n" + "="*60)
    print("FINAL EVALUATION SUMMARY")
    print("="*60)
    for exp_name, res in all_results.items():
        print(f"\n[{res['status']}] {res['description']} ({exp_name})")
        if res["status"] == "SUCCESS":
            print(f"  mAP50     : {res.get('mAP50', 'N/A'):.4f}" if res.get('mAP50') is not None else "  mAP50     : N/A")
            print(f"  mAP50-95  : {res.get('mAP50_95', 'N/A'):.4f}" if res.get('mAP50_95') is not None else "  mAP50-95  : N/A")
            print(f"  Precision : {res.get('Precision', 'N/A'):.4f}" if res.get('Precision') is not None else "  Precision : N/A")
            print(f"  Recall    : {res.get('Recall', 'N/A'):.4f}" if res.get('Recall') is not None else "  Recall    : N/A")
            per_class = res.get("per_class")
            if isinstance(per_class, dict) and per_class:
                print("  Per-class:")
                for cls, m in per_class.items():
                    print(f"    {cls:35s} AP50={m.get('AP50', 0):.3f}  AP50-95={m.get('AP50-95', 0):.3f}  P={m.get('Precision', 0):.3f}  R={m.get('Recall', 0):.3f}")
        else:
            print(f"  ERROR: {res.get('error', 'Unknown')}")

    return all_results


if __name__ == "__main__":
    main()

