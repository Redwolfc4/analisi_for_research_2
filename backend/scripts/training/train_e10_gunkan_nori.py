#!/usr/bin/env python3
"""Task 08: Pilot (3 epochs) + Full Training (30 epochs) for E10_gunkan_nori_expansion."""
import hashlib
import json
from pathlib import Path
from ultralytics import YOLO

ROOT = Path(".")
DATA_YAML = (ROOT / "backend/data/sushi_v8_gunkan_nori_expanded/data.yaml").resolve()
PROJECT_DIR = str((ROOT / "backend/runs/sushi").resolve())
E9D_WEIGHTS = ROOT / "backend/runs/sushi/E9_D_synthetic_expansion/weights/best.pt"
DOCS_DIR = ROOT / "docs/07_final_scientific_closure/phase_01_1_gunkan_nori_expansion"
DOCS_MAN = DOCS_DIR / "manifests"


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    DOCS_MAN.mkdir(parents=True, exist_ok=True)

    # 1. Pilot Training (3 epochs)
    pilot_model = YOLO(str(E9D_WEIGHTS))
    pilot_res = pilot_model.train(
        data=str(DATA_YAML),
        epochs=3,
        imgsz=640,
        batch=16,
        optimizer="AdamW",
        lr0=0.0003,
        seed=42,
        deterministic=True,
        amp=True,
        workers=2,
        cache=False,
        device=0,
        project=PROJECT_DIR,
        name="E10_pilot_3ep",
        exist_ok=True,
        verbose=True,
    )
    pilot_best = Path("backend/runs/sushi/E10_pilot_3ep/weights/best.pt")
    pilot_results_dict = getattr(pilot_res, "results_dict", None) or {}
    pilot_info = {
        "pilot_epochs": 3,
        "checkpoint_created": pilot_best.exists(),
        "results_dict": {k: round(float(v), 5) for k, v in pilot_results_dict.items()},
    }
    (DOCS_MAN / "pilot_training_results.json").write_text(json.dumps(pilot_info, indent=2), encoding="utf-8")
    print("PILOT_OK:", json.dumps(pilot_info))

    # 2. Full Training (30 epochs)
    full_model = YOLO(str(E9D_WEIGHTS))
    full_res = full_model.train(
        data=str(DATA_YAML),
        epochs=30,
        patience=12,
        imgsz=640,
        batch=16,
        optimizer="AdamW",
        lr0=0.0003,
        seed=42,
        deterministic=True,
        amp=True,
        workers=2,
        cache=False,
        device=0,
        project=PROJECT_DIR,
        name="E10_gunkan_nori_expansion",
        exist_ok=True,
        verbose=True,
    )
    run_dir = Path("backend/runs/sushi/E10_gunkan_nori_expansion")
    best_pt = run_dir / "weights/best.pt"
    last_pt = run_dir / "weights/last.pt"
    full_results_dict = getattr(full_res, "results_dict", None) or {}
    ckpt_manifest = {
        "experiment": "E10_gunkan_nori_expansion",
        "init_checkpoint": str(E9D_WEIGHTS),
        "init_sha256": sha256_file(E9D_WEIGHTS),
        "best_pt": str(best_pt),
        "best_sha256": sha256_file(best_pt) if best_pt.exists() else None,
        "last_pt": str(last_pt),
        "last_sha256": sha256_file(last_pt) if last_pt.exists() else None,
        "final_val_metrics": {k: round(float(v), 5) for k, v in full_results_dict.items()},
    }
    (DOCS_MAN / "checkpoint_manifest.json").write_text(json.dumps(ckpt_manifest, indent=2), encoding="utf-8")
    print("E10_FULL_TRAINING_COMPLETE:", json.dumps(ckpt_manifest, indent=2))


if __name__ == "__main__":
    main()
