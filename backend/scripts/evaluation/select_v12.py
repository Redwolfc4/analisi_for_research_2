#!/usr/bin/env python3
"""Choose the detector on validation images only. Rule fixed before any candidate was scored:
the highest mean of mAP50-95 on the validation set and on valid_zoom (close-up crops of validation images).
With v13 a third term was added before any v13 model was trained: F1 of gunkan_nori at application settings on valid_real
(three photographs with seven gunkan and one without). The v12 result on the photographs from other places was known by then.
Test images and the photographs from other places are not read here. Usage: select_v12.py OUT.json NAME=WEIGHTS ..."""
import json, sys, tempfile
from pathlib import Path
from evaluate_v11 import B, G, YOLO, boxes_of, match, predict, val
D = B/"data/sushi_v13_real_gunkan"; out = {}
for a in sys.argv[2:]:
    n, w = a.split("=", 1); m = YOLO(w)
    with tempfile.TemporaryDirectory() as t:
        r = {s: val(m, sorted((D/s/"images").iterdir()), Path(t)) for s in ("valid", "valid_zoom")}
    out[n] = {s: {k: round(v[k], 2) for k in ("F1", "mAP50", "mAP50_95")}|{"gunkan_AP50_95": round(v["per_class"][13]["AP50_95"], 2)} for s, v in r.items()}
    tp = ex = ms = 0
    for p in sorted((D/"valid_real/images").iterdir()):
        q, W, H = predict(m, p); g = boxes_of(D/"valid_real/labels"/(p.stem+".txt"), W, H); a_, b_, c_ = match([b for b in q if b[0] == G], g); tp += len(a_); ex += len(b_); ms += len(c_)
    f1 = 200*tp/(2*tp+ex+ms); out[n]["valid_real"] = dict(found=tp, missed=ms, extra=ex, F1=round(f1, 2))
    out[n]["score"] = round((r["valid"]["mAP50_95"]+r["valid_zoom"]["mAP50_95"]+f1)/3, 2); print(n, out[n], flush=True)
print("CHOSEN", max(out, key=lambda k: out[k]["score"])); Path(sys.argv[1]).write_text(json.dumps(out, indent=1))
