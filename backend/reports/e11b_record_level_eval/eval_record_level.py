"""Record-level evaluation of the Sushi AI application path on the internal test set.
For each image: run the application path (E11-B, conf 0.30, NMS IoU 0.55, containment 0.40, recipe method,
default fallback on) and compare the exported record (pieces per class, recipe kcal) with the record built
from the approved annotations of the same image. Predictions are matched to annotations greedily by IoU >= 0.50."""
import sys, os, json, re, random
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path.insert(0, ROOT); os.chdir(ROOT)
import cv2, numpy as np
from backend.machine_learning.yolo_service import YoloInferenceService
from backend.machine_learning.calorie_service import CalorieEstimationService
D = ROOT + "/backend/data/sushi_v9_hard_negative_curated/test_internal"
ys = YoloInferenceService.get_instance(); cs = CalorieEstimationService.get_instance()
OUT = os.path.dirname(os.path.abspath(__file__))

def g(o, k):
    return o.get(k) if isinstance(o, dict) else getattr(o, k)

import yaml
NAMES = yaml.safe_load(open(ROOT + "/backend/data/sushi_v9_hard_negative_curated/data.yaml"))["names"]
NAMES = NAMES if isinstance(NAMES, list) else [NAMES[i] for i in sorted(NAMES)]
# unit recipe energy per class id (0-based), from the same calorie service
unit = {}
for c in range(21):
    p = cs.process_plate(raw_detections=[dict(bbox=[0, 0, 10, 10], class_id=c, class_name=NAMES[c], confidence=1.0)],
                         method="B2", iou_thresh=0.55, containment_thresh=0.40)
    unit[c] = float(g(p["summary"], "total_estimated_kcal"))

def iou(a, b):
    ix = max(0, min(a[2], b[2]) - max(a[0], b[0])); iy = max(0, min(a[3], b[3]) - max(a[1], b[1])); i = ix * iy
    u = (a[2]-a[0])*(a[3]-a[1]) + (b[2]-b[0])*(b[3]-b[1]) - i
    return i / u if u > 0 else 0.0

recs = {}
files = sorted(os.listdir(D + "/images"))
for f in files:
    img = cv2.imdecode(np.fromfile(f"{D}/images/{f}", np.uint8), cv2.IMREAD_COLOR); H, W = img.shape[:2]
    gt = []
    lf = f"{D}/labels/{os.path.splitext(f)[0]}.txt"
    for line in open(lf) if os.path.exists(lf) else []:
        if line.strip():
            c, x, y, w, h = map(float, line.split()[:5])
            gt.append((int(c), [(x-w/2)*W, (y-h/2)*H, (x+w/2)*W, (y+h/2)*H]))
    det, _, diag = ys.predict(image_bgr=img, conf_thresh=0.30, iou_thresh=0.55, auto_mode=True, return_diagnostics=True)
    plate = cs.process_plate(raw_detections=det, method="B2", iou_thresh=0.55, containment_thresh=0.40)
    pred = [(int(g(d, "class_id")), list(map(float, g(d, "bbox"))), float(g(d, "estimated_kcal")))
            for d in plate["detections"] if not g(d, "excluded_from_total")]
    total_pred = float(g(plate["summary"], "total_estimated_kcal"))
    pairs = sorted(((iou(pb, gb), i, j) for i, (_, pb, _) in enumerate(pred) for j, (_, gb) in enumerate(gt)), reverse=True)
    up, ug, m = set(), set(), []
    for v, i, j in pairs:
        if v < 0.5: break
        if i in up or j in ug: continue
        up.add(i); ug.add(j); m.append((i, j))
    tp = [(i, j) for i, j in m if pred[i][0] == gt[j][0]]
    sub = [(i, j) for i, j in m if pred[i][0] != gt[j][0]]
    extra = [i for i in range(len(pred)) if i not in up]
    miss = [j for j in range(len(gt)) if j not in ug]
    kcal_gt = sum(unit[c] for c, _ in gt)
    cnt = lambda L: {c: sum(1 for x in L if x == c) for c in set(L)}
    recs[f] = dict(source=re.sub(r"\.rf\.[0-9a-f]+\.jpg$", "", f), strategy=diag.get("strategy"),
                   n_gt=len(gt), n_pred=len(pred), kcal_gt=round(kcal_gt, 2), kcal_pred=round(total_pred, 2),
                   class_counts_match=cnt([c for c, _, _ in pred]) == cnt([c for c, _ in gt]),
                   tp=len(tp), sub=len(sub), extra=len(extra), miss=len(miss),
                   dk_sub=round(sum(pred[i][2] - unit[gt[j][0]] for i, j in sub), 2),
                   dk_extra=round(sum(pred[i][2] for i in extra), 2),
                   dk_miss=round(-sum(unit[gt[j][0]] for j in miss), 2),
                   dk_tp=round(sum(pred[i][2] - unit[gt[j][0]] for i, j in tp), 2))
    print(f[:60], recs[f]["n_gt"], recs[f]["n_pred"], recs[f]["kcal_gt"], recs[f]["kcal_pred"], flush=True)

def summarize(keys):
    R = [recs[k] for k in keys]; n = len(R)
    err = [r["kcal_pred"] - r["kcal_gt"] for r in R]; cerr = [r["n_pred"] - r["n_gt"] for r in R]
    rel = [abs(e) / r["kcal_gt"] * 100 for e, r in zip(err, R) if r["kcal_gt"] > 0]
    return dict(images=n, pieces_gt=sum(r["n_gt"] for r in R), pieces_pred=sum(r["n_pred"] for r in R),
                exact_total_count=sum(c == 0 for c in cerr) / n * 100,
                exact_class_counts=sum(r["class_counts_match"] for r in R) / n * 100,
                count_mae=float(np.mean(np.abs(cerr))), count_bias=float(np.mean(cerr)),
                kcal_mae=float(np.mean(np.abs(err))), kcal_bias=float(np.mean(err)),
                kcal_mape=float(np.mean(rel)), kcal_median_ape=float(np.median(rel)),
                kcal_within_10pct=sum(1 for e, r in zip(err, R) if r["kcal_gt"] > 0 and abs(e) / r["kcal_gt"] <= 0.10) / n * 100,
                total_gt_kcal=sum(r["kcal_gt"] for r in R), total_pred_kcal=sum(r["kcal_pred"] for r in R),
                tp=sum(r["tp"] for r in R), sub=sum(r["sub"] for r in R), extra=sum(r["extra"] for r in R), miss=sum(r["miss"] for r in R),
                dk_sub=sum(r["dk_sub"] for r in R), dk_extra=sum(r["dk_extra"] for r in R), dk_miss=sum(r["dk_miss"] for r in R),
                dk_tp=sum(r["dk_tp"] for r in R),
                fallback_images=sum(1 for r in R if r["strategy"] not in (None, "direct")))

src = {}
for k in files: src.setdefault(recs[k]["source"], []).append(k)
first = [sorted(v)[0] for v in src.values()]
res = {"all_images": summarize(files), "one_per_source_first": summarize(first)}
draws = []
for s in range(20):
    rng = random.Random(s); draws.append(summarize([rng.choice(sorted(v)) for v in src.values()]))
res["one_per_source_20draws_mean"] = {k: float(np.mean([d[k] for d in draws])) for k in draws[0]}
res["one_per_source_20draws_sd"] = {k: float(np.std([d[k] for d in draws], ddof=1)) for k in draws[0]}
pub = [k for k in first if k.startswith("public")]; pri = [k for k in first if k.startswith("private")]
res["one_per_source_first_public"] = summarize(pub); res["one_per_source_first_private"] = summarize(pri)
res["unit_kcal"] = unit
json.dump({"summary": res, "records": recs}, open(OUT + "/results.json", "w"), indent=1)
print(json.dumps(res, indent=1))
