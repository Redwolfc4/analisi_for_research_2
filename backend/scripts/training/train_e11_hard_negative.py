#!/usr/bin/env python3
"""E11 Task 09: Pilot (3 ep), E11_control (20 ep on v8), and E11_B_hard_negative_200 (20 ep on v9)."""
import hashlib
import json
from pathlib import Path
from ultralytics import YOLO

ROOT = Path(".")
V8_YAML = str((ROOT / "backend/data/sushi_v8_gunkan_nori_expanded/data.yaml").resolve())
V9_YAML = str((ROOT / "backend/data/sushi_v9_hard_negative_curated/data.yaml").resolve())
PROJECT_DIR = str((ROOT / "backend/runs/sushi").resolve())
E10_PT = ROOT / "backend/runs/sushi/E10_gunkan_nori_expansion/weights/best.pt"
DOCS_MAN = ROOT / "docs/07_final_scientific_closure/phase_01_1_e11_hard_negative_remediation/manifests"


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def run_train(name: str, data_yaml: str, epochs: int):
    model = YOLO(str(E10_PT))
    res = model.train(
        data=data_yaml,
        epochs=epochs,
        patience=10,
        imgsz=640,
        batch=16,
        optimizer="AdamW",
        lr0=0.0002,
        seed=42,
        deterministic=True,
        amp=True,
        workers=2,
        cache=False,
        device=0,
        project=PROJECT_DIR,
        name=name,
        exist_ok=True,
        verbose=True,
    )
    run_dir = Path(PROJECT_DIR) / name
    best_pt = run_dir / "weights/best.pt"
    return {
        "experiment": name,
        "data_yaml": data_yaml,
        "epochs": epochs,
        "best_pt": str(best_pt),
        "best_sha256": sha256_file(best_pt) if best_pt.exists() else None,
        "val_metrics": {k: round(float(v), 5) for k, v in res.results_dict.items()},
    }


def main():
    DOCS_MAN.mkdir(parents=True, exist_ok=True)
    pilot_info = run_train("E11_pilot_3ep", V9_YAML, 3)
    (DOCS_MAN / "pilot_training_results.json").write_text(json.dumps(pilot_info, indent=2), encoding="utf-8")
    print("E11_PILOT_OK:", json.dumps(pilot_info))

    ctrl_info = run_train("E11_control", V8_YAML, 20)
    print("E11_CONTROL_OK:", json.dumps(ctrl_info))

    e11b_info = run_train("E11_B_hard_negative_200", V9_YAML, 20)
    print("E11_B_OK:", json.dumps(e11b_info))

    manifest = {
        "init_checkpoint": str(E10_PT),
        "init_sha256": sha256_file(E10_PT),
        "experiments": {"E11_pilot_3ep": pilot_info, "E11_control": ctrl_info, "E11_B_hard_negative_200": e11b_info},
    }
    (DOCS_MAN / "checkpoint_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print("E11_ALL_TRAINING_DONE")


if __name__ == "__main__":
    main()

