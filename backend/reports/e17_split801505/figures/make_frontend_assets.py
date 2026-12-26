"""Images of the evaluation page for E17: curves, confusion matrix, recall per topping, and predictions on nine test images."""
import json, sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

H = Path(__file__).resolve().parent; B = H.parents[2]; PUB = B.parent/"frontend/public/evaluation"
for src, dst, width in (("fig5_pr_f1_test.png", "curves_test.png", 1362), ("fig6_confusion_test.png", "confusion_matrix_test.png", 1502)):
    im = Image.open(H/src).convert("RGB"); im.resize((width, round(width*im.height/im.width)), Image.LANCZOS).save(PUB/dst, optimize=True)

T = json.loads((B/"reports/v18_eval_20261226/E17_seed42.json").read_text())["topping"]; I, X = T["internal"], T["real"]
rows = [("Roe", I["roe"], X["roe"]), ("Cream", I["cream"], None), ("Any topping\n(public)", I["public_any"], None), ("Tuna", None, X["tuna"]), ("Other", None, X["other"])]
plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"], "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
fig, ax = plt.subplots(figsize=(6.4, 2.8)); w = 0.36
for i, (_, a, b) in enumerate(rows):
    for d, k, col, l in ((a, -1, "#0077BB", "Internal test set"), (b, 1, "#EE7733", "Photographs from other places")):
        if d:
            v = 100*d.get("found", 0)/d["total"]; ax.bar(i+k*w/2, v, w, color=col, label=l if i == 0 else None); ax.text(i+k*w/2, v+2, f"{d.get('found', 0)}/{d['total']}", ha="center", fontsize=8)
        else: ax.text(i+k*w/2, 2, "no data", ha="center", fontsize=7.5, color="#666666", rotation=90)
ax.set_xticks(range(len(rows))); ax.set_xticklabels([r[0] for r in rows]); ax.set_xlabel("Topping"); ax.set_ylabel("Recall of gunkan_nori (%)"); ax.set_ylim(0, 112); ax.legend(frameon=False, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, 1.2), ncol=2)
fig.savefig(PUB/"topping_recall.png", dpi=190, bbox_inches="tight", facecolor="white")

# nine public test photographs at equal distances in the file list, one per source; not chosen by result
from ultralytics import YOLO
files, seen = [], set()
for f in sorted((B/"data/sushi_v18_split801505/test_internal/images").glob("public__*")):
    if (s := f.name.split(".rf.")[0]) not in seen: seen.add(s); files.append(f)
pick = [files[round(k*(len(files)-1)/8)] for k in range(9)]; sheet = Image.new("RGB", (1200, 1200))
for k, r in enumerate(YOLO(B/"runs/sushi/E17_split801505/weights/best.pt").predict([str(f) for f in pick], conf=0.30, iou=0.55, imgsz=640, verbose=False)):
    sheet.paste(Image.fromarray(r.plot(line_width=2, font_size=11)[..., ::-1]).resize((400, 400), Image.LANCZOS), (k % 3*400, k//3*400))
sheet.save(PUB/"test_predictions.jpg", quality=90)
