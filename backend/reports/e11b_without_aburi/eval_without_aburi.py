"""E11-B validation and internal test metrics with and without the aburi pair (class IDs 10 and 11,
classes 11 and 12 in the manuscript). Class means follow Ultralytics: mean over classes with labels."""
import os, json
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
os.chdir(ROOT)
from ultralytics import YOLO
OUT = os.path.dirname(os.path.abspath(__file__))
D = ROOT + "/backend/data/sushi_v9_hard_negative_curated"
names = open(D + "/data.yaml").read().split("names:")[1]
y = OUT + "/data_eval.yaml"
open(y, "w").write(f"path: {D}\ntrain: train/images\nval: valid/images\ntest: test_internal/images\nnc: 21\nnames:{names}")
m = YOLO(ROOT + "/backend/runs/sushi/E11_B_hard_negative_200/weights/best.pt")
res = {}
for split in ("val", "test"):
    r = m.val(data=y, split=split, imgsz=640, batch=16, workers=0, verbose=False, plots=False,
              project=OUT + "/runs", name=split, exist_ok=True)
    b = r.box; idx = list(b.ap_class_index)
    per = {int(c): dict(p=float(b.p[i]), r=float(b.r[i]), ap50=float(b.ap50[i]), ap=float(b.ap[i])) for i, c in enumerate(idx)}
    def mean(keep):
        ks = [c for c in per if c in keep]; n = len(ks)
        P = sum(per[c]["p"] for c in ks)/n; R = sum(per[c]["r"] for c in ks)/n
        return dict(classes=n, P=100*P, R=100*R, F1=200*P*R/(P+R), mAP50=100*sum(per[c]["ap50"] for c in ks)/n, mAP=100*sum(per[c]["ap"] for c in ks)/n)
    res[split] = dict(all=mean(set(per)), without_aburi=mean(set(per) - {10, 11}), per_class=per)
json.dump(res, open(OUT + "/results.json", "w"), indent=1)
for s in res: print(s, {k: {a: round(v, 2) for a, v in res[s][k].items()} for k in ("all", "without_aburi")})
