#!/usr/bin/env python3
"""Retrain the full E11-B lineage (COCO -> E9-D -> E10 -> E11-B) on the gap-30 split v10.

The v7/v8 folders no longer exist, so their v10 counterparts are image lists over v10/train:
  stage 1 (E9-D):  v10 train without syn_gn_* and syn_hn_*
  stage 2 (E10):   v10 train without syn_hn_*
  stage 3 (E11-B): v10 train
Hyperparameters are read from each original run's args.yaml. Checkpoints are chosen on validation only.
"""
import json
from pathlib import Path

import yaml
from ultralytics import YOLO

ROOT = Path(__file__).resolve().parents[3]
V9 = ROOT / "backend/data/sushi_v9_hard_negative_curated"
V10 = ROOT / "backend/data/sushi_v10_gap30_split"
OUT = ROOT / "backend/runs/sushi_revised_e11b_chain"
STAGES = [
    ("S1_E9D_v10", "E9_D_synthetic_expansion", ("syn_gn_", "syn_hn_"), 2801),
    ("S2_E10_v10", "E10_gunkan_nori_expansion", ("syn_hn_",), 3021),
    ("S3_E11B_v10", "E11_B_hard_negative_200", (), 3231),
]
DROP = {"model", "data", "project", "name", "exist_ok", "save_dir", "resume", "mode", "task", "device"}


def images(ds, excluded):
    return sorted(p for p in (ds / "train/images").iterdir() if not (excluded and p.name.startswith(excluded)))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    names = yaml.safe_load((V9 / "data.yaml").read_text())["names"]
    weights, log = ROOT / "backend/weights/yolov8n.pt", []
    for name, orig, excluded, expected in STAGES:
        assert len(images(V9, excluded)) == expected, "v9 reconstruction does not match the original run"
        run = OUT / name
        assert not run.exists(), f"{run} exists; refusing to overwrite"
        imgs = images(V10, excluded)
        lst = OUT / f"{name}_train.txt"
        lst.write_text("\n".join(map(str, imgs)) + "\n")
        data = OUT / f"{name}.yaml"
        data.write_text(yaml.safe_dump({"path": str(V10), "train": str(lst), "val": "valid/images",
                                        "test": "test_internal/images", "names": names}, sort_keys=False))
        args = yaml.safe_load((ROOT / "backend/runs/sushi" / orig / "args.yaml").read_text())
        args = {k: v for k, v in args.items() if k not in DROP and v is not None}
        print("STAGE", name, len(imgs), "init", weights, flush=True)
        YOLO(str(weights)).train(data=str(data), project=str(OUT), name=name, exist_ok=False, device=0, **args)
        log.append({"stage": name, "original": orig, "init": str(weights), "train_images": len(imgs)})
        weights = run / "weights/best.pt"
        assert weights.exists()
    (OUT / "chain.json").write_text(json.dumps(log, indent=2))
    print("ALL_DONE", flush=True)


if __name__ == "__main__":
    main()
