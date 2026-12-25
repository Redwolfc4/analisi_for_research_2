#!/usr/bin/env python3
"""Three-step training from COCO weights on a v11 dataset, using the recipes of the original runs.
  step 1: train without the synthetic gunkan images   (recipe of E9-D)
  step 2: full v11 train                              (recipe of E10)
  step 3: full v11 train, lower learning rate         (recipe of E11-control / E11-B)
Checkpoints are chosen on validation only. Usage: train_v11_chain.py DATASET_DIR OUT_DIR SEED [SEED ...]
The start weights are weights/yolov8n.pt unless the variable INIT names another file in weights/."""
import json, os, sys
from pathlib import Path
import yaml
from ultralytics import YOLO

B = Path(__file__).resolve().parents[2]
STEPS = [("S1", "E9_D_synthetic_expansion", "syn_gn_"), ("S2", "E10_gunkan_nori_expansion", None), ("S3", "E11_B_hard_negative_200", None)]
DROP = {"model", "data", "project", "name", "exist_ok", "save_dir", "resume", "mode", "task", "device", "seed"}


def main():
    ds, out, seeds = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), [int(s) for s in sys.argv[3:]]
    names = yaml.safe_load((ds/"data.yaml").read_text())["names"]; out.mkdir(parents=True, exist_ok=True)
    for seed in seeds:
        w = B/"weights"/os.environ.get("INIT", "yolov8n.pt"); log = []
        for step, orig, skip in STEPS:
            name = f"{step}_seed{seed}"; assert not (out/name).exists(), name
            imgs = sorted(p for p in (ds/"train/images").iterdir() if not (skip and p.name.startswith(skip)))
            lst = out/f"{step}_train.txt"; lst.write_text("\n".join(map(str, imgs))+"\n")
            y = out/f"{step}.yaml"; y.write_text(yaml.safe_dump(dict(path=str(ds), train=str(lst), val="valid/images", test="test_internal/images", names=names), sort_keys=False))
            a = {k: v for k, v in yaml.safe_load((B/"runs/sushi"/orig/"args.yaml").read_text()).items() if k not in DROP and v is not None}
            print("STEP", name, len(imgs), w, flush=True)
            YOLO(str(w)).train(data=str(y), project=str(out), name=name, exist_ok=False, device=0, seed=seed, **a)
            log.append(dict(step=name, recipe=orig, init=str(w), images=len(imgs))); w = out/name/"weights/best.pt"; assert w.exists()
        (out/f"chain_seed{seed}.json").write_text(json.dumps(log, indent=1)); print("SEED_DONE", seed, flush=True)
    print("ALL_DONE", flush=True)


if __name__ == "__main__":
    main()
