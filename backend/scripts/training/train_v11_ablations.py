#!/usr/bin/env python3
"""Diagnostic runs: same three-step chain and recipes as E12 and E11-B (v10), one change put back at a time.
Usage: train_v11_ablations.py CONFIG:SEED [CONFIG:SEED ...]"""
import json, sys
from pathlib import Path
import yaml
from ultralytics import YOLO
from train_v11_chain import DROP
B = Path(__file__).resolve().parents[2]; GN, HN = "syn_gn_", "syn_hn_"
CFG = {"v10": "sushi_v10_gap30_split", "oldsalmon": "sushi_v11_abl_oldsalmon", "withhn": "sushi_v11_abl_withhn"}
STEPS = [("S1", "E9_D_synthetic_expansion", (GN, HN)), ("S2", "E10_gunkan_nori_expansion", (HN,)), ("S3", "E11_B_hard_negative_200", ())]


def main():
    for arg in sys.argv[1:]:
        cfg, seed = arg.split(":"); seed = int(seed); ds = B/"data"/CFG[cfg]; out = B/"runs/sushi_v11_ablation"/cfg; out.mkdir(parents=True, exist_ok=True)
        names = yaml.safe_load((ds/"data.yaml").read_text())["names"]; w = B/"weights/yolov8n.pt"; log = []
        for step, orig, skip in STEPS:
            name = f"{step}_seed{seed}"; assert not (out/name).exists(), name
            imgs = sorted(p for p in (ds/"train/images").iterdir() if not (skip and p.name.startswith(skip)))
            lst = out/f"{step}_train.txt"; lst.write_text("\n".join(map(str, imgs))+"\n"); y = out/f"{step}.yaml"
            y.write_text(yaml.safe_dump(dict(path=str(ds), train=str(lst), val="valid/images", test="test_internal/images", names=names), sort_keys=False))
            a = {k: v for k, v in yaml.safe_load((B/"runs/sushi"/orig/"args.yaml").read_text()).items() if k not in DROP and v is not None}
            print("STEP", cfg, name, len(imgs), flush=True); YOLO(str(w)).train(data=str(y), project=str(out), name=name, exist_ok=False, device=0, seed=seed, **a)
            w = out/name/"weights/best.pt"; log.append(dict(step=name, images=len(imgs), recipe=orig)); assert w.exists()
        (out/f"chain_seed{seed}.json").write_text(json.dumps(log, indent=1)); print("RUN_DONE", cfg, seed, flush=True)
    print("ALL_DONE", flush=True)


if __name__ == "__main__":
    main()
