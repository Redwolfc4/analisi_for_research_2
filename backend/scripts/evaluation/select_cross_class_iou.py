#!/usr/bin/env python3
"""Choose on the validation split the IoU above which two boxes of different classes count as one piece.

Class-wise NMS keeps two boxes when one object gets two class names. The box with the lower confidence is dropped when
its IoU with a kept box of another class reaches the threshold. Criterion: mean energy MAE over the three E14 seeds.
"""
import json, sys
import numpy as np, yaml
from pathlib import Path
import evaluate_v11 as ev
from ultralytics import YOLO
ev.DS = ev.B/"data/sushi_v14_relabel"; ev.CROSS_CLASS_IOU = 1.01
imgs = sorted((ev.DS/"valid/images").iterdir()); first = {}
for p in imgs: first.setdefault(ev.SRC(p.name), p)
T = [0.5, 0.6, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 1.01]; res = {t: [] for t in T}
for s in (42, 123, 2026):
    m = YOLO(str(ev.R/f"sushi_v14/yolov8n/S3_seed{s}/weights/best.pt")); P = []
    for p in first.values():
        L, W, H = ev.predict(m, p); P.append((L, ev.boxes_of(ev.DS/"valid/labels"/(p.stem+".txt"), W, H)))
    for t in T:
        e = []; c = []; x = 0; good = 0
        for L, g in P:
            K = ev.one_class_per_piece(L, t); x += len(L)-len(K); e.append(abs(sum(ev.energies(K))-sum(ev.energies(g)))); c.append(sorted(q[0] for q in K) == sorted(q[0] for q in g))
        res[t].append(dict(removed=x, kcal_mae=float(np.mean(e)), exact_class=100*float(np.mean(c))))
out = {str(t): {k: float(np.mean([r[k] for r in v])) for k in v[0]} for t, v in res.items()}
for t, v in out.items(): print(t, {k: round(x, 3) for k, x in v.items()})
Path(sys.argv[1]).write_text(json.dumps(dict(split="validation", images=len(first), mean_of_seeds=out), indent=1))
