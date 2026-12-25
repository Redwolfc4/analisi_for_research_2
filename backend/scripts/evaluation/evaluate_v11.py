#!/usr/bin/env python3
"""Score detectors on the corrected v11 labels (gunkan classes merged into gunkan_nori).

Older detectors still predict capelin_roe_gunkan (1), corn_mayo_gunkan (12) and tobiko_gunkan (20). Their boxes are
mapped to gunkan_nori (13) and class-wise NMS is applied once more, so all detectors face the same labels and rules.
The mapping changes nothing for detectors trained on v11.

Usage: evaluate_v11.py OUT_DIR MODEL [MODEL ...]     (names from MODELS below)
Writes OUT_DIR/<model>.json with
  box       Ultralytics validator, conf 0.001, NMS IoU 0.7 (and 0.6 on the full test set), 640 px, batch 16
  records   application settings (conf 0.30, NMS IoU 0.55): counts, recipe energy, FP/FN per class
  topping   recall of gunkan_nori per topping, on the internal test set and on the real photographs
  negative  boxes on the real photographs without a gunkan
"""
import csv, json, random, re, sys, tempfile
from collections import Counter, defaultdict
from pathlib import Path
import cv2, numpy as np, torch, yaml
from torchvision.ops import batched_nms
from ultralytics import YOLO
from ultralytics.models.yolo.detect import DetectionValidator

B = Path(__file__).resolve().parents[2]
DS = B/"data/sushi_v11_gunkan_unified"; V9 = B/"data/sushi_v9_hard_negative_curated"; TOP = B/"data/gunkan_topping_test"
R = B/"runs"
MODELS = {"E11B_original": R/"sushi/E11_B_hard_negative_200/weights/best.pt",
          "E11_control": R/"sushi/E11_control/weights/best.pt",
          "E11B_v10": R/"sushi_revised_e11b_chain/S3_E11B_v10/weights/best.pt",
          **{f"E11B_v10_seed{s}": R/f"sushi_v11_ablation/v10/S3_seed{s}/weights/best.pt" for s in (123, 2026)},
          **{f"E12_seed{s}": R/f"sushi_v11/S3_seed{s}/weights/best.pt" for s in (42, 123, 2026)},
          **{f"E12_nogap_seed{s}": R/f"sushi_v11_nogap/S3_seed{s}/weights/best.pt" for s in (42, 123, 2026)},
          **{f"{n}_v12_seed{s}": R/f"sushi_v12/{n}/S3_seed{s}/weights/best.pt" for n in ("yolov8n", "yolov8s", "yolo11s") for s in (42, 123, 2026)},
          **{f"{n}_v13_seed{s}": R/f"sushi_v13/{n}/S3_seed{s}/weights/best.pt" for n in ("yolov8n", "yolov8s", "yolo11s") for s in (42, 123, 2026)},
          "yolov8s_v11_seed42": R/"sushi_v12/yolov8s_v11data/S3_seed42/weights/best.pt"}
CROSS_CLASS_IOU = 1.01  # off; evaluate_v14.py uses the value of the application
PUBLIC_TOPPING_UNKNOWN = False  # True for the piece labels: the added public gunkan have no topping label
G = 13; MERGE = {1: 13, 12: 13, 20: 13}
MAIN = ("E11B_original", "E12_seed42")  # models with curves and the draws of one image per source
NAMES = yaml.safe_load((DS/"data.yaml").read_text())["names"]
ENERGY = {int(r["class_id"]): float(r["b2_calculated_kcal"]) for r in csv.DictReader(open(B/"data/schemas/recipe_energy_reference_v5.csv"))}
OLD_TOPPING = {1: "roe", 20: "roe", 12: "cream"}
SRC = lambda n: n.split(".rf.")[0]


class MergedValidator(DetectionValidator):
    def postprocess(self, preds):
        out = super().postprocess(preds)
        for d in out:
            c = d["cls"].clone()
            for o, n in MERGE.items(): c[c == o] = n
            keep = batched_nms(d["bboxes"].float(), d["conf"].float(), c, self.args.iou)
            d["cls"] = c
            for k in d: d[k] = d[k][keep]
        return out


def val(model, images, tmp, iou=0.7, curves=False):
    lst = tmp/"list.txt"; lst.write_text("\n".join(map(str, images))+"\n")
    y = tmp/"d.yaml"; y.write_text(yaml.safe_dump(dict(path=str(DS), train=str(lst), val=str(lst), test=str(lst), names=NAMES)))
    v = model.val(validator=MergedValidator, data=str(y), split="test", imgsz=640, batch=16, conf=0.001, iou=iou, workers=0, device=0,
                  plots=curves, verbose=False, project=str(tmp), name="v", exist_ok=True)
    b = v.box
    out = dict(images=len(images), P=b.mp*100, R=b.mr*100, F1=200*b.mp*b.mr/(b.mp+b.mr), mAP50=b.map50*100, mAP50_95=b.map*100, classes=len(b.ap_class_index),
               per_class={int(c): dict(P=b.p[i]*100, R=b.r[i]*100, AP50=b.ap50[i]*100, AP50_95=b.ap[i]*100) for i, c in enumerate(b.ap_class_index)})
    if curves:
        out["curves"] = dict(classes=[int(c) for c in b.ap_class_index], px=np.asarray(b.px).tolist(), precision=np.asarray(b.prec_values).tolist(), f1=np.asarray(b.f1_curve).tolist())
        out["confusion"] = v.confusion_matrix.matrix.tolist()
    return out


def boxes_of(path, W, H):
    t = path.read_text().split("\n") if path.exists() else []
    r = []
    for l in t:
        if l.strip():
            c, x, y, w, h = map(float, l.split()[:5]); r.append((int(c), [(x-w/2)*W, (y-h/2)*H, (x+w/2)*W, (y+h/2)*H]))
    return r


def iou(a, b):
    i = max(0, min(a[2], b[2])-max(a[0], b[0]))*max(0, min(a[3], b[3])-max(a[1], b[1]))
    u = (a[2]-a[0])*(a[3]-a[1])+(b[2]-b[0])*(b[3]-b[1])-i
    return i/u if u > 0 else 0.0


def predict(model, path, conf=0.30):
    img = cv2.imdecode(np.fromfile(path, np.uint8), cv2.IMREAD_COLOR); H, W = img.shape[:2]
    b = model.predict(img, conf=conf, iou=0.55, imgsz=640, device=0, verbose=False)[0].boxes
    c = b.cls.clone()
    for o, n in MERGE.items(): c[c == o] = n
    k = batched_nms(b.xyxy.float(), b.conf.float(), c, 0.55)
    return one_class_per_piece([(int(c[i]), [round(float(v), 2) for v in b.xyxy[i]], float(b.conf[i])) for i in k], CROSS_CLASS_IOU), W, H


def one_class_per_piece(boxes, t):
    """Of two boxes of different classes on the same piece (IoU >= t), keep the one with the higher confidence."""
    keep = []
    for q in sorted(boxes, key=lambda q: -q[2]):
        if all(q[0] == k[0] or iou(q[1], k[1]) < t for k in keep): keep.append(q)
    return keep


def energies(boxes):
    """Recipe energy of each box: one detected piece counts as one full piece, as in the application."""
    return [ENERGY[b[0]] for b in boxes]


def match(pred, gt):
    pairs = sorted(((iou(p[1], g[1]), i, j) for i, p in enumerate(pred) for j, g in enumerate(gt)), reverse=True)
    up, ug, m = set(), set(), []
    for v, i, j in pairs:
        if v < 0.5: break
        if i not in up and j not in ug: up.add(i); ug.add(j); m.append((i, j))
    return m, [i for i in range(len(pred)) if i not in up], [j for j in range(len(gt)) if j not in ug]


def summary(L):
    n = len(L); ce = [r["n_pred"]-r["n_gt"] for r in L]; ke = [r["kcal_pred"]-r["kcal_gt"] for r in L]
    ape = [abs(e)/r["kcal_gt"]*100 for e, r in zip(ke, L) if r["kcal_gt"] > 0]; S = lambda k: sum(r[k] for r in L)
    tp, sub, ex, ms = S("tp"), S("sub"), S("extra"), S("miss")
    return dict(images=n, pieces_gt=S("n_gt"), pieces_pred=S("n_pred"), exact_total=100*sum(c == 0 for c in ce)/n, exact_class=100*sum(r["class_match"] for r in L)/n,
                count_mae=float(np.mean(np.abs(ce))), kcal_mae=float(np.mean(np.abs(ke))), mape=float(np.mean(ape)), median_ape=float(np.median(ape)),
                **{f"within_{t}": 100*sum(a <= t for a in ape)/len(ape) for t in (5, 10, 20)},
                total_gt_kcal=S("kcal_gt"), total_pred_kcal=S("kcal_pred"), total_diff_pct=100*(S("kcal_pred")/S("kcal_gt")-1),
                tp=tp, sub=sub, extra=ex, miss=ms, piece_precision=100*tp/(tp+sub+ex), piece_recall=100*tp/(tp+sub+ms), class_accuracy=100*tp/(tp+sub),
                dk_extra=S("dk_extra"), dk_miss=S("dk_miss"), dk_sub=S("dk_sub"), dk_sub_abs=S("dk_sub_abs"))


def ci(L, B_=10000):
    """Percentile bootstrap over images (one image per source photograph)."""
    rng = np.random.default_rng(0); a = np.array([[r["n_pred"] == r["n_gt"], r["class_match"], abs(r["n_pred"]-r["n_gt"]), abs(r["kcal_pred"]-r["kcal_gt"]),
                                                   abs(r["kcal_pred"]-r["kcal_gt"])/r["kcal_gt"] if r["kcal_gt"] else np.nan] for r in L], float)
    m = np.array([np.nanmean(a[rng.integers(0, len(a), len(a))], 0) for _ in range(B_)])*[100, 100, 1, 1, 100]
    return {k: np.percentile(m[:, i], [2.5, 97.5]).tolist() for i, k in enumerate(("exact_total", "exact_class", "count_mae", "kcal_mae", "mape"))}


def main():
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    test = sorted((DS/"test_internal/images").iterdir()); valid = sorted((DS/"valid/images").iterdir())
    pub = [p for p in test if p.name.startswith("public")]; pri = [p for p in test if p.name.startswith("private")]
    groups = defaultdict(list)
    for p in test: groups[SRC(p.name)].append(p)
    first = {v[0].name for v in groups.values()}
    for name in sys.argv[2:]:
        m = YOLO(str(MODELS[name])); main_model = name in MAIN; res = dict(model=name, weights=str(MODELS[name].relative_to(B)))
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            res["box"] = dict(test=val(m, test, t, curves=main_model), test_iou06=val(m, test, t, iou=0.6), valid=val(m, valid, t, curves=main_model),
                              test_public=val(m, pub, t), test_private=val(m, pri, t))
            if main_model:
                dr = [val(m, pick(groups, s), t) for s in range(20)]
                res["box"]["one_per_source_20"] = {k: [float(np.mean([d[k] for d in dr])), float(np.std([d[k] for d in dr], ddof=1))] for k in ("P", "R", "F1", "mAP50", "mAP50_95")}
        # records at application settings
        rec = {}; pc = defaultdict(Counter); conf_pairs = Counter(); top = defaultdict(Counter)
        for p in test:
            pred, W, H = predict(m, p); lab = DS/"test_internal/labels"/(p.stem+".txt"); gt = boxes_of(lab, W, H)
            mt, ex, ms = match(pred, gt); ep, eg = energies(pred), energies(gt); ok = [(i, j) for i, j in mt if pred[i][0] == gt[j][0]]; sb = [(i, j) for i, j in mt if pred[i][0] != gt[j][0]]
            for i, j in ok: pc[gt[j][0]]["TP"] += 1
            for i, j in sb: pc[gt[j][0]]["FN"] += 1; pc[pred[i][0]]["FP"] += 1; conf_pairs[f"{NAMES[gt[j][0]]} -> {NAMES[pred[i][0]]}"] += 1
            for i in ex: pc[pred[i][0]]["FP"] += 1
            for j in ms: pc[gt[j][0]]["FN"] += 1
            for r in range(21): pc[r]["n"] += sum(g[0] == r for g in gt)
            old = [g for g in boxes_of(V9/"test_internal/labels"/(p.stem+".txt"), W, H) if g[0] in OLD_TOPPING]; hit = {j for _, j in ok}
            for j, g in enumerate(gt):
                if g[0] != G: continue
                if PUBLIC_TOPPING_UNKNOWN and p.name.startswith("public"): top["public_any"]["total"] += 1; top["public_any"]["found"] += j in hit; continue
                near = max(old, key=lambda o: iou(o[1], g[1]), default=None)
                k = OLD_TOPPING[near[0]] if near and iou(near[1], g[1]) > 0.9 else "roe"  # the 9 added boxes were checked by eye: all roe
                top[k]["total"] += 1; top[k]["found"] += j in hit
            rec[p.name] = dict(source=SRC(p.name), n_gt=len(gt), n_pred=len(pred), kcal_gt=round(sum(eg), 2), kcal_pred=round(sum(ep), 2),
                               class_match=Counter(g[0] for g in gt) == Counter(q[0] for q in pred), tp=len(ok), sub=len(sb), extra=len(ex), miss=len(ms),
                               dk_extra=sum(ep[i] for i in ex), dk_miss=-sum(eg[j] for j in ms), dk_sub=sum(ep[i]-eg[j] for i, j in sb),
                               dk_sub_abs=sum(abs(ep[i]-eg[j]) for i, j in sb))
        F = [rec[k] for k in sorted(first)]; sub = lambda s: [r for r in F if r["source"].startswith(s)]
        res["records"] = dict(all=summary(list(rec.values())), one_per_source=summary(F), public=summary(sub("public")), private=summary(sub("private")),
                              ci95=dict(one_per_source=ci(F), public=ci(sub("public")), private=ci(sub("private"))),
                              per_class={NAMES[c]: dict(n=v["n"], TP=v["TP"], FP=v["FP"], FN=v["FN"]) for c, v in sorted(pc.items()) if v["n"] or v["FP"]},
                              confusions=dict(conf_pairs.most_common()), images=rec)
        # real photographs per topping
        rows = list(csv.DictReader(open(TOP/"objects.csv"))); byp = defaultdict(list)
        for r in rows: byp[(r["group"], r["photo"])].append(r)
        real = defaultdict(Counter); det = []; neg = []
        for (g, ph), rr in sorted(byp.items()):
            f = next((TOP/g/"images").glob(ph+".*")); pred, W, H = predict(m, f)
            if g == "positive":
                gt = [(G, [float(r["x0"])*W, float(r["y0"])*H, float(r["x1"])*W, float(r["y1"])*H]) for r in rr]; mt, ex, ms = match(pred, gt); lk = {j: i for i, j in mt}
                for j, r in enumerate(rr):
                    good = j in lk and pred[lk[j]][0] == G; real[r["topping"]]["total"] += 1; real[r["topping"]]["found"] += good
                    det.append(dict(photo=ph, topping=r["topping"], result="found" if good else (NAMES[pred[lk[j]][0]] if j in lk else "missed")))
                real["_"]["extra_gunkan"] += sum(pred[i][0] == G for i in ex); real["_"]["extra_other"] += sum(pred[i][0] != G for i in ex)
            elif g == "negative":
                neg.append(dict(photo=ph, boxes=[dict(cls=NAMES[q[0]], conf=round(q[2], 3), kcal=ENERGY[q[0]]) for q in pred]))
        res["topping"] = dict(internal={k: dict(v) for k, v in top.items()}, real={k: dict(v) for k, v in real.items()}, real_objects=det); res["negative"] = neg
        (out/f"{name}.json").write_text(json.dumps(res, indent=1, default=float))
        s = res["box"]["test"]; o = res["records"]["one_per_source"]
        print(name, {k: round(s[k], 2) for k in ("P", "R", "F1", "mAP50", "mAP50_95", "classes")}, {k: round(o[k], 2) for k in ("exact_class", "exact_total", "kcal_mae", "mape")}, res["topping"]["internal"], res["topping"]["real"], sum(len(n["boxes"]) for n in neg), flush=True)


def pick(groups, seed):
    rnd = random.Random(seed); return [rnd.choice(v) for _, v in sorted(groups.items())]


if __name__ == "__main__":
    main()
