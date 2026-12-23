#!/usr/bin/env python3
"""Retraining on the gap-30 split (v10) with paired controls on v9.

Runs from the repository root. New outputs only, under backend/runs/sushi_revised/.
Experiments (all seed 42, AdamW, imgsz 640, batch 16, deterministic):
  B1_e10init_v10   init E10 best.pt, data v10, 20 epochs, lr0 2e-4 (E11-B recipe, contaminated init)
  C0_scratch_v9    init yolov8n.pt (COCO), data v9,  30 epochs, lr0 3e-4
  C1_scratch_v10   init yolov8n.pt (COCO), data v10, 30 epochs, lr0 3e-4
Checkpoint = best validation fitness (Ultralytics default). The test split is never used for selection.
Final evaluation on test_internal (identical images in v9 and v10) for these runs and for the old E11-B baseline.
"""
import csv
import hashlib
import json
import platform
import sys
import time
from datetime import datetime
from pathlib import Path

import torch
import ultralytics
from ultralytics import YOLO

ROOT = Path(".").resolve()
B = ROOT / "backend"
OUT = B / "runs/sushi_revised"
REP = B / "reports/leakage_audit_20261223"
V9 = str(B / "data/sushi_v9_hard_negative_curated/data.yaml")
V10 = str(B / "data/sushi_v10_gap30_split/data.yaml")
E10 = B / "runs/sushi/E10_gunkan_nori_expansion/weights/best.pt"
COCO = B / "weights/yolov8n.pt"
E11B = B / "runs/sushi/E11_B_hard_negative_200/weights/best.pt"

EXPS = [
    dict(name="B1_e10init_v10", model=E10, data=V10, epochs=20, lr0=0.0002),
    dict(name="C0_scratch_v9", model=COCO, data=V9, epochs=30, lr0=0.0003),
    dict(name="C1_scratch_v10", model=COCO, data=V10, epochs=30, lr0=0.0003),
]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def train(e):
    run = OUT / e["name"]
    if (run / "weights/best.pt").exists():
        print("skip (exists):", e["name"], flush=True)
        return
    t0 = time.time()
    YOLO(str(e["model"])).train(
        data=e["data"], epochs=e["epochs"], patience=10, imgsz=640, batch=16, optimizer="AdamW",
        lr0=e["lr0"], seed=42, deterministic=True, amp=True, workers=2, cache=False, device=0,
        close_mosaic=10, project=str(OUT), name=e["name"], exist_ok=False, verbose=True,
    )
    meta = dict(
        experiment=e["name"], init=str(e["model"]), init_sha256=sha(e["model"]), data=e["data"],
        epochs_requested=e["epochs"], lr0=e["lr0"], seed=42, optimizer="AdamW", imgsz=640, batch=16,
        started=datetime.fromtimestamp(t0).isoformat(), seconds=round(time.time() - t0, 1),
        best_sha256=sha(run / "weights/best.pt"), last_sha256=sha(run / "weights/last.pt"),
        python=platform.python_version(), torch=torch.__version__, ultralytics=ultralytics.__version__,
        gpu=torch.cuda.get_device_name(0),
    )
    (run / "experiment_metadata.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")


def _gt_counts():
    lab = B / "data/sushi_v10_gap30_split/test_internal/labels"
    gt, n = {}, 0
    for f in lab.glob("*.txt"):
        n += 1
        for ln in f.read_text().splitlines():
            if ln.strip():
                c = int(ln.split()[0])
                gt[c] = gt.get(c, 0) + 1
    return gt, n


GT, N_IMG = _gt_counts()


def evaluate(name, weights, rows, per_class_rows):
    m = YOLO(str(weights))
    r = m.val(data=V10, split="test", imgsz=640, batch=16, conf=0.001, iou=0.6, workers=2, device=0,
              project=str(OUT / "_eval"), name=name, exist_ok=True, plots=True, verbose=False)
    b = r.box
    p, rc = float(b.mp), float(b.mr)
    rows.append(dict(model=name, weights_sha256=sha(weights), precision=round(p, 5), recall=round(rc, 5),
                     f1=round(2 * p * rc / (p + rc), 5) if p + rc else 0, map50=round(float(b.map50), 5),
                     map50_95=round(float(b.map), 5), n_images=N_IMG, n_instances=sum(GT.values())))
    for i, c in enumerate(b.ap_class_index):
        per_class_rows.append(dict(model=name, class_id=int(c), class_name=r.names[int(c)],
                                   n_instances=GT.get(int(c), 0), precision=round(float(b.p[i]), 5),
                                   recall=round(float(b.r[i]), 5), ap50=round(float(b.ap50[i]), 5), ap50_95=round(float(b.ap[i]), 5)))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for e in EXPS:
        train(e)
    rows, pc = [], []
    evaluate("A_E11B_baseline_v9", E11B, rows, pc)
    for e in EXPS:
        evaluate(e["name"], OUT / e["name"] / "weights/best.pt", rows, pc)
    for fn, data in (("metrics_comparison.csv", rows), ("per_class_metrics.csv", pc)):
        with open(REP / fn, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(data[0]))
            w.writeheader()
            w.writerows(data)
    print("ALL_DONE", datetime.now().isoformat(), flush=True)


if __name__ == "__main__":
    sys.exit(main())
