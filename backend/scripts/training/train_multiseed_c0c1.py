#!/usr/bin/env python3
"""Extra seeds for the C0/C1 pair. Same recipe as train_revised_split.py; only the seed changes.
Outputs: backend/runs/sushi_revised_seeds/{C0,C1}_seed{S}/ and reports/.../multi_seed_*.csv. Never overwrites.
Checkpoint = best validation fitness; the test split is used only for the final evaluation."""
import csv, hashlib, json, platform, sys, time
from datetime import datetime
from pathlib import Path
import torch, ultralytics
from ultralytics import YOLO

B = Path(".").resolve() / "backend"
OUT = B / "runs/sushi_revised_seeds"
REP = B / "reports/leakage_audit_20261223"
V9 = str(B / "data/sushi_v9_hard_negative_curated/data.yaml")
V10 = str(B / "data/sushi_v10_gap30_split/data.yaml")
COCO = B / "weights/yolov8n.pt"
SEEDS = [123, 2026]
EXPS = [dict(name=f"{k}_seed{s}", seed=s, data=d) for s in SEEDS for k, d in (("C0_v9", V9), ("C1_v10", V10))]
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()

def train(e):
    run = OUT / e["name"]
    if (run / "weights/best.pt").exists():
        print("skip", e["name"], flush=True); return
    t0 = time.time()
    YOLO(str(COCO)).train(data=e["data"], epochs=30, patience=10, imgsz=640, batch=16, optimizer="AdamW",
        lr0=0.0003, seed=e["seed"], deterministic=True, amp=True, workers=2, cache=False, device=0,
        close_mosaic=10, project=str(OUT), name=e["name"], exist_ok=False, verbose=True)
    meta = dict(experiment=e["name"], init=str(COCO), init_sha256=sha(COCO), data=e["data"], epochs_requested=30,
        lr0=0.0003, seed=e["seed"], optimizer="AdamW", imgsz=640, batch=16, started=datetime.fromtimestamp(t0).isoformat(),
        seconds=round(time.time() - t0, 1), best_sha256=sha(run / "weights/best.pt"), last_sha256=sha(run / "weights/last.pt"),
        python=platform.python_version(), torch=torch.__version__, ultralytics=ultralytics.__version__, gpu=torch.cuda.get_device_name(0))
    (run / "experiment_metadata.json").write_text(json.dumps(meta, indent=2))

lab = B / "data/sushi_v10_gap30_split/test_internal/labels"
GT, N = {}, 0
for f in lab.glob("*.txt"):
    N += 1
    for ln in f.read_text().splitlines():
        if ln.strip(): GT[int(ln.split()[0])] = GT.get(int(ln.split()[0]), 0) + 1

def evaluate(e, rows, pc):
    w = OUT / e["name"] / "weights/best.pt"
    r = YOLO(str(w)).val(data=V10, split="test", imgsz=640, batch=16, conf=0.001, iou=0.6, workers=2, device=0,
        project=str(OUT / "_eval"), name=e["name"], exist_ok=True, plots=True, verbose=False)
    b = r.box; p, rc = float(b.mp), float(b.mr)
    rows.append(dict(model=e["name"], seed=e["seed"], weights_sha256=sha(w), precision=round(p, 5), recall=round(rc, 5),
        f1=round(2*p*rc/(p+rc), 5), map50=round(float(b.map50), 5), map50_95=round(float(b.map), 5), n_images=N, n_instances=sum(GT.values())))
    for i, c in enumerate(b.ap_class_index):
        pc.append(dict(model=e["name"], seed=e["seed"], class_id=int(c), class_name=r.names[int(c)], n_instances=GT.get(int(c), 0),
            precision=round(float(b.p[i]), 5), recall=round(float(b.r[i]), 5), ap50=round(float(b.ap50[i]), 5), ap50_95=round(float(b.ap[i]), 5)))

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for e in EXPS: train(e)
    rows, pc = [], []
    for e in EXPS: evaluate(e, rows, pc)
    for fn, d in (("multi_seed_metrics.csv", rows), ("multi_seed_per_class.csv", pc)):
        with open(REP / fn, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(d[0])); w.writeheader(); w.writerows(d)
    print("ALL_DONE", datetime.now().isoformat(), flush=True)

if __name__ == "__main__":
    sys.exit(main())
