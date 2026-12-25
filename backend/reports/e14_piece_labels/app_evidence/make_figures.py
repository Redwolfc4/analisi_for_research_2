"""Figure 2 (workflow), Figure 9 (application screenshots) and Figure 10 (photograph 0344) for detector E14.
Run capture_app.cjs first. Data for Figure 10: raw_api_response_0344.json and the corrected v14 label of the same image."""
import json
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch
from PIL import Image

HERE = Path(__file__).resolve().parent; B = HERE.parents[2]
plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"], "font.size": 8})
BLUE, ORANGE = "#0077BB", "#EE7733"


def workflow():
    fig = plt.figure(figsize=(6.6, 4.5)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 100); ax.set_ylim(0, 68); ax.axis("off")
    ed, tx, sub = "#7F98A3", "#1D3038", "#4F626B"
    def box(x, y, t, s):
        ax.add_patch(Rectangle((x, y), 44.5, 10, fc="#F7FAFC", ec=ed, lw=1.3))
        ax.text(x+1.7, y+6.6, t, fontsize=10.5, fontweight="bold", color=tx, va="center"); ax.text(x+1.7, y+2.9, s, fontsize=8.3, color=sub, va="center")
    def down(x, y): ax.annotate("", (x, y-4.4), (x, y-0.6), arrowprops=dict(arrowstyle="-|>", color=ed, lw=1.3))
    ax.text(3, 64.5, "A  DETECTION EXPERIMENT", fontsize=10.5, fontweight="bold", color=tx, va="center")
    ax.text(52.5, 64.5, "B  APPLICATION WORKFLOW", fontsize=10.5, fontweight="bold", color=tx, va="center")
    ax.plot([50, 50], [5, 65], color="#C5D1D7", lw=1.2)
    A = [("Label audit and correction", "One gunkan class; one box per visible piece"), ("Dataset v14, 16 classes", "2,664 train · 549 val · 484 test"),
         ("Training of the v14 detector", "YOLOv8n · 3 steps · 3 seeds · 640 px"), ("Detection evaluation", "Internal test and gunkan topping photos")]
    P = [("Plate photograph", "Upload one sushi plate image"), ("v14 detector", "Detect sushi boxes and class labels"),
         ("Piece counting", "Count retained boxes by predicted class"), ("B2 energy estimation", "Recipe kcal per piece and plate; JSON/CSV")]
    for i in range(4):
        y = 50-15*i
        for x, L in ((3, A), (52.5, P)):
            box(x, y, *L[i]); down(x+22, y) if i < 3 else None
    ax.annotate("", (52.2, 42.0), (47.8, 23.5), arrowprops=dict(arrowstyle="-|>", color=ed, lw=1.3, ls="--"))
    fig.savefig(HERE/"fig2_workflow.png", dpi=330, facecolor="white")


def screenshots():
    a, b, c = (Image.open(HERE/f"app_{n}.png").convert("RGB") for n in ("a_upload", "b_detections", "c_summary"))
    fig = plt.figure(figsize=(6.9, 4.75)); total = 6.9; h = 4.45
    left = 2.75; right = total-left-0.12
    ax = fig.add_axes([0, 0, left/total, h/4.75]); ax.imshow(a); ax.axis("off"); ax.set_anchor("N"); ax.set_title("(a) Before upload", fontsize=9, fontweight="bold", loc="left", pad=4)
    wb = right*0.565; wc = right-wb-0.06
    for x, w, im, t in ((left+0.12, wb, b, "(b) Detected pieces"), (left+0.12+wb+0.06, wc, c, "(c) Plate summary and energy")):
        ax = fig.add_axes([x/total, 0, w/total, h/4.75]); ax.imshow(im); ax.axis("off"); ax.set_anchor("N"); ax.set_title(t, fontsize=9, fontweight="bold", loc="left", pad=4)
    fig.savefig(HERE/"fig9_app.png", dpi=400, bbox_inches="tight", pad_inches=0.03, facecolor="white")


def photo():
    api = json.load(open(HERE/"raw_api_response_0344.json")); img = Image.open(HERE/"golden_plate_0344.jpg").convert("RGB"); W, H = img.size
    label = next((B/"data/sushi_v14_relabel/test_internal/labels").glob("*Pro_0344_jpg.rf.08ad*.txt"))
    gt = []
    for line in open(label):
        k, x, y, w, h = map(float, line.split()); gt.append((int(k), [(x-w/2)*W, (y-h/2)*H, (x+w/2)*W, (y+h/2)*H]))
    def iou(a, b):
        i = max(0, min(a[2], b[2])-max(a[0], b[0]))*max(0, min(a[3], b[3])-max(a[1], b[1]))
        return i/((a[2]-a[0])*(a[3]-a[1])+(b[2]-b[0])*(b[3]-b[1])-i)
    dets = []
    for d in api["detections"]:
        best = max(((iou(d["bbox"], g), k) for k, g in gt), default=(0, None)); tp = best[0] >= 0.5 and best[1] == d["class_id"]
        dets.append(dict(n=d["detection_id"], cls=d["detected_class"], conf=d["detection_confidence"], kcal=d["estimated_kcal"], box=d["bbox"], iou=best[0], tp=tp))
    S = api["summary"]; good = sum(d["kcal"] for d in dets if d["tp"]); extra = [d for d in dets if not d["tp"]]
    fig = plt.figure(figsize=(7.0, 3.85)); ax = fig.add_axes([0, 0, 0.55, 1]); ax.imshow(img, extent=(0, W, H, 0)); ax.set_xlim(0, W); ax.set_ylim(H, 0); ax.axis("off")
    R = 17; placed = []
    def clash(cx, cy):
        if cx-R < 0 or cy-R < 0 or cx+R > W or cy+R > H: return True
        if any(abs(px-cx) < 2*R+2 and abs(py-cy) < 2*R+2 for px, py in placed): return True
        return any(x0-R < cx < x1+R and y0-R < cy < y1+R for x0, y0, x1, y1 in (d["box"] for d in dets))
    for d in dets:
        x0, y0, x1, y1 = d["box"]; c = BLUE if d["tp"] else ORANGE
        ax.add_patch(Rectangle((x0, y0), x1-x0, y1-y0, fill=False, lw=3.2, ec="white")); ax.add_patch(Rectangle((x0, y0), x1-x0, y1-y0, fill=False, lw=1.6, ec=c, ls="-" if d["tp"] else (0, (3, 2))))
        for q in ((x0-R-3, y0+R), (x1+R+3, y0+R), (x0-R-3, y1-R), (x1+R+3, y1-R), (x0+R, y0-R-3), (x0+R, y1+R+3), (x1-R, y1+R+3), (x0-R-3, (y0+y1)/2), (x1+R+3, (y0+y1)/2)):
            if not clash(*q): break
        else: raise SystemExit(f"no free place for badge {d['n']}")
        placed.append(q); cx, cy = q
        ax.add_patch(FancyBboxPatch((cx-R, cy-R), 2*R, 2*R, boxstyle="round,pad=0,rounding_size=6", fc=c, ec="white", lw=1.2)); ax.text(cx, cy, str(d["n"]), ha="center", va="center", color="white", fontsize=8.5, fontweight="bold")
    p = fig.add_axes([0.575, 0, 0.425, 1]); p.axis("off"); p.set_xlim(0, 1); p.set_ylim(0, 1)
    p.text(0, 0.965, "Exported record (E14, confidence 0.30)", fontsize=9, fontweight="bold", va="top"); y = 0.87
    for x, t, ha in ((0, "No.", "left"), (0.09, "Predicted class", "left"), (0.66, "Conf.", "right"), (0.83, "kcal", "right"), (1, "IoU", "right")): p.text(x, y, t, fontsize=7.5, fontweight="bold", ha=ha, va="center")
    p.plot([0, 1], [y-0.035]*2, color="black", lw=0.8); y -= 0.085
    for d in dets:
        c = BLUE if d["tp"] else ORANGE
        p.add_patch(FancyBboxPatch((0, y-0.027), 0.055, 0.054, boxstyle="round,pad=0,rounding_size=0.01", fc=c, ec="none")); p.text(0.0275, y, str(d["n"]), ha="center", va="center", color="white", fontsize=7.5, fontweight="bold")
        for x, t, ha in ((0.09, d["cls"]+("*" if d["cls"] == "gunkan_nori" else ""), "left"), (0.66, f"{d['conf']:.2f}", "right"), (0.83, f"{d['kcal']:.2f}", "right"), (1, f"{d['iou']:.2f}" if d["tp"] else "–", "right")): p.text(x, y, t, fontsize=7.5, ha=ha, va="center")
        y -= 0.066
    p.plot([0, 1], [y+0.03]*2, color="black", lw=0.8); y -= 0.01
    p.text(0.09, y, f"Total: {S['total_pieces_detected']} pieces, {len({d['cls'] for d in dets})} classes, {S['total_estimated_weight_g']:.1f} g", fontsize=7.5, fontweight="bold", va="center"); p.text(0.83, y, f"{S['total_estimated_kcal']:.2f}", fontsize=7.5, fontweight="bold", ha="right", va="center")
    y -= 0.07; p.add_patch(Rectangle((0, y-0.018), 0.07, 0.036, fill=False, ec=BLUE, lw=1.6)); p.text(0.1, y, f"Matches an annotation (IoU ≥ 0.50, same class): {good:.2f} kcal", fontsize=7, va="center")
    y -= 0.055; p.add_patch(Rectangle((0, y-0.018), 0.07, 0.036, fill=False, ec=ORANGE, lw=1.6, ls=(0, (3, 2)))); p.text(0.1, y, "No annotation: item cut by the image border", fontsize=7, va="center")
    y -= 0.055; p.text(0, y, "* Base energy of rice and nori; the topping is not included.", fontsize=7, color="#444444", va="center")
    fig.savefig(HERE/"fig10_0344.png", dpi=300, bbox_inches="tight", pad_inches=0.03, facecolor="white")
    print("0344:", len(dets), S["total_estimated_kcal"], "matched", round(good, 2), "extra", [(d["cls"], d["kcal"], round(d["conf"], 2)) for d in extra], "annotated", len(gt))


if __name__ == "__main__":
    workflow(); screenshots(); photo()
