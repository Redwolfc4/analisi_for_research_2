"""Figure 7: E11-B predictions on photograph 0344 with the exported recipe-energy record.
Data: raw_api_response_0344.json (application export) and the approved YOLO label of the same image.
Numbered badges replace in-image text labels so no label overlaps a box or another label."""
import json, os, itertools
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); EV = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(EV, "..", "..", ".."))
LABEL = os.path.join(ROOT, "backend/data/sushi_v9_hard_negative_curated/test_internal/labels/"
        "private__WIN_20260701_13_58_36_Pro_0344_jpg.rf.08ad30a796eee349efa1308af0a97cae.txt")
api = json.load(open(os.path.join(EV, "raw_api_response_0344.json")))
img = Image.open(os.path.join(EV, "golden_plate_0344.jpg")).convert("RGB"); W, H = img.size

gt = []
for line in open(LABEL):
    c, x, y, w, h = map(float, line.split())
    gt.append((int(c), [(x-w/2)*W, (y-h/2)*H, (x+w/2)*W, (y+h/2)*H]))
def iou(a, b):
    ix = max(0, min(a[2], b[2]) - max(a[0], b[0])); iy = max(0, min(a[3], b[3]) - max(a[1], b[1]))
    i = ix*iy; return i / ((a[2]-a[0])*(a[3]-a[1]) + (b[2]-b[0])*(b[3]-b[1]) - i)
dets = []
for d in api["detections"]:
    best = max(((iou(d["bbox"], g), c) for c, g in gt), default=(0, None))
    tp = best[0] >= 0.5 and best[1] == d["class_id"]
    dets.append(dict(n=d["detection_id"], cls=d["detected_class"], conf=d["detection_confidence"],
                     kcal=d["estimated_kcal"], box=d["bbox"], iou=best[0] if tp else 0.0, tp=tp))
total = api["summary"]["total_estimated_kcal"]; mass = api["summary"]["total_estimated_weight_g"]
ann_kcal = sum(d["kcal"] for d in dets if d["tp"])

plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
                     "font.size": 8, "savefig.dpi": 300})
TP_C, FP_C = "#0077BB", "#EE7733"
fig = plt.figure(figsize=(7.0, 3.85))
ax = fig.add_axes([0.0, 0.0, 0.55, 1.0]); ax.imshow(img, extent=(0, W, H, 0)); ax.set_xlim(0, W); ax.set_ylim(H, 0); ax.axis("off")

R = 17  # badge half-size in image pixels
placed = []
def clash(cx, cy):
    if cx-R < 0 or cy-R < 0 or cx+R > W or cy+R > H: return True
    for px, py in placed:
        if abs(px-cx) < 2*R+2 and abs(py-cy) < 2*R+2: return True
    for d in dets:  # do not cover any box edge region
        x0, y0, x1, y1 = d["box"]
        if x0-R < cx < x1+R and y0-R < cy < y1+R and not (x0+R < cx < x1-R and y0+R < cy < y1-R): return True
    return False
for d in dets:
    x0, y0, x1, y1 = d["box"]; c = TP_C if d["tp"] else FP_C
    ax.add_patch(Rectangle((x0, y0), x1-x0, y1-y0, fill=False, lw=3.2, ec="white"))
    ax.add_patch(Rectangle((x0, y0), x1-x0, y1-y0, fill=False, lw=1.6, ec=c, ls="-" if d["tp"] else (0, (3, 2))))
    cands = [(x0-R-3, y0+R), (x1+R+3, y0+R), (x0-R-3, y1-R), (x1+R+3, y1-R), (x0+R, y0-R-3), (x0+R, y1+R+3),
             (x1-R, y1+R+3), (x0-R-3, (y0+y1)/2), (x1+R+3, (y0+y1)/2)]
    cx, cy = next(p for p in cands if not clash(*p)); placed.append((cx, cy))
    ax.add_patch(FancyBboxPatch((cx-R, cy-R), 2*R, 2*R, boxstyle="round,pad=0,rounding_size=6", fc=c, ec="white", lw=1.2))
    ax.text(cx, cy, str(d["n"]), ha="center", va="center", color="white", fontsize=8.5, fontweight="bold")

# right panel: per-prediction record
p = fig.add_axes([0.575, 0.0, 0.425, 1.0]); p.axis("off"); p.set_xlim(0, 1); p.set_ylim(0, 1)
p.text(0, 0.965, "Exported record (E11-B, confidence 0.30)", fontsize=9, fontweight="bold", va="top")
cols = [(0.0, "No.", "left"), (0.09, "Predicted class", "left"), (0.66, "Conf.", "right"), (0.83, "kcal", "right"), (1.0, "IoU", "right")]
y = 0.87
for x, t, ha in cols: p.text(x, y, t, fontsize=7.5, fontweight="bold", ha=ha, va="center")
p.plot([0, 1], [y-0.035, y-0.035], color="black", lw=0.8)
y -= 0.085
for d in dets:
    c = TP_C if d["tp"] else FP_C
    p.add_patch(FancyBboxPatch((0.0, y-0.027), 0.055, 0.054, boxstyle="round,pad=0,rounding_size=0.01", fc=c, ec="none"))
    p.text(0.0275, y, str(d["n"]), ha="center", va="center", color="white", fontsize=7.5, fontweight="bold")
    p.text(0.09, y, d["cls"], fontsize=7.5, va="center")
    p.text(0.66, y, f"{d['conf']:.2f}", fontsize=7.5, ha="right", va="center")
    p.text(0.83, y, f"{d['kcal']:.2f}", fontsize=7.5, ha="right", va="center")
    p.text(1.0, y, f"{d['iou']:.2f}" if d["tp"] else "–", fontsize=7.5, ha="right", va="center")
    y -= 0.068
p.plot([0, 1], [y+0.03, y+0.03], color="black", lw=0.8)
y -= 0.01
p.text(0.09, y, f"Total: 8 pieces, 6 classes, {mass:.0f} g", fontsize=7.5, fontweight="bold", va="center")
p.text(0.83, y, f"{total:.2f}", fontsize=7.5, fontweight="bold", ha="right", va="center")
y -= 0.075
p.add_patch(Rectangle((0.0, y-0.018), 0.07, 0.036, fill=False, ec=TP_C, lw=1.6))
p.text(0.1, y, f"Matches an annotation (IoU ≥ 0.50, same class): {ann_kcal:.2f} kcal", fontsize=7, va="center")
y -= 0.06
p.add_patch(Rectangle((0.0, y-0.018), 0.07, 0.036, fill=False, ec=FP_C, lw=1.6, ls=(0, (3, 2))))
p.text(0.1, y, "Unannotated piece cut by the image border", fontsize=7, va="center")
y -= 0.06
p.text(0.0, y, "Energy is a recipe reference, not measured intake.", fontsize=7, color="#444444", va="center")
out = os.path.join(HERE, "figure7_0344.png"); fig.savefig(out, dpi=300, bbox_inches="tight", pad_inches=0.03, facecolor="white")
print(out, [(d["n"], d["tp"], round(d["iou"], 2)) for d in dets], placed)
