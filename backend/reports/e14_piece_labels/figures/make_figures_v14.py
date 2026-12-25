"""Detection figures for E14 (YOLOv8n, piece labels, 16 classes) and the evaluation page, from stored results only."""
import csv, json
from collections import Counter
from pathlib import Path
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import yaml

H = Path(__file__).resolve().parent; B = H.parents[2]; E = H.parent/"evaluation/new"; PUB = B.parent/"frontend/public/evaluation"
DS = B/"data/sushi_v14_relabel"; N = yaml.safe_load((DS/"data.yaml").read_text())["names"]; IDS = [i for i in N if not N[i].startswith("reserved_")]
plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"], "font.size": 9, "axes.spines.top": False, "axes.spines.right": False, "savefig.dpi": 300, "savefig.bbox": "tight", "savefig.facecolor": "white"})
C = ["#0077BB", "#EE7733", "#009988"]; R = json.loads((E/"E14_seed42.json").read_text())


def save(fig, name, pub=None):
    fig.savefig(H/name)
    if pub: fig.savefig(PUB/pub, dpi=200)
    plt.close(fig)


def count(split):
    c = Counter()
    for f in (DS/split/"labels").glob("*.txt"):
        for l in f.read_text().splitlines():
            if l.strip(): c[int(l.split()[0])] += 1
    return c


# class distribution
D = [("Training", count("train")), ("Validation", count("valid")), ("Internal test", count("test_internal"))]
y = np.arange(len(IDS)); h = 0.27; fig, ax = plt.subplots(figsize=(6.9, 6.0))
for k, (lab, c) in enumerate(D): ax.barh(y+(k-1)*h, [c[i] for i in IDS], h, color=C[k], label=lab)
ax.set_yticks(y); ax.set_yticklabels([N[i] for i in IDS], fontsize=8); ax.invert_yaxis(); ax.set_xscale("symlog", linthresh=10); ax.set_xlim(0, 4000)
ax.set_xticks([0, 10, 100, 1000]); ax.set_xticklabels(["0", "10", "100", "1,000"]); ax.set_xlabel("Annotated boxes (symmetric log scale)"); ax.legend(frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(0.4, -0.09), fontsize=8); save(fig, "fig3_class_distribution.png")

# losses of the third step
L = [{k.strip(): float(v) for k, v in r.items()} for r in csv.DictReader(open(B/"runs/sushi_v14/yolov8n/S3_seed42/results.csv"))]; ep = [r["epoch"] for r in L]
fig, ax = plt.subplots(1, 3, figsize=(6.9, 2.5))
for a, k, t in zip(ax, ("box", "cls", "dfl"), ("Box loss", "Classification loss", "Distribution focal loss")):
    a.plot(ep, [r[f"train/{k}_loss"] for r in L], color=C[0], lw=1.6, label="Training"); a.plot(ep, [r[f"val/{k}_loss"] for r in L], color=C[1], lw=1.6, ls="--", label="Validation")
    a.set_xlabel("Epoch"); a.set_ylabel(t); a.set_xticks([1, 5, 10, 15, 20]); a.set_ylim(0)
ax[0].legend(frameon=False, fontsize=8, loc="lower left"); fig.tight_layout(); save(fig, "fig4_losses.png")
print("losses first/last", {k: (L[0][k], L[-1][k]) for k in L[0] if "loss" in k}, "time", L[-1].get("time"))

# PR and F1 curves on the internal test set
c = R["box"]["test"]["curves"]; px = np.array(c["px"]); pr = np.array(c["precision"]); f1 = np.array(c["f1"]); low = {10, 11}
fig, ax = plt.subplots(1, 2, figsize=(6.9, 3.1)); rx = np.linspace(0, 1, pr.shape[1])
for a, X, Y in ((ax[0], rx, pr), (ax[1], px, f1)):
    for i, k in enumerate(c["classes"]):
        if k not in low: a.plot(X, Y[i], color="#BBBBBB", lw=0.7, label="Other classes" if i == 0 else None)
    a.plot(X, Y[c["classes"].index(10)], color=C[1], lw=1.4, ls="--", label=N[10]); a.plot(X, Y[c["classes"].index(11)], color="#CC3311", lw=1.4, ls=":", label=N[11])
    a.plot(X, Y.mean(0), color=C[0], lw=2, label="Mean of 16 classes"); a.set_xlim(0, 1); a.set_ylim(0, 1.02)
ax[0].set(xlabel="Recall", ylabel="Precision"); ax[1].set(xlabel="Confidence threshold", ylabel="F1"); ax[0].legend(frameon=False, fontsize=7.5, loc="lower left"); fig.tight_layout(); save(fig, "fig5_pr_f1_test.png", "curves_test.png")
m = f1.mean(0); print("F1 peak", m.max(), px[m.argmax()], "at 0.30", np.interp(0.30, px, m))

# confusion matrix on the internal test set (rows predicted, columns annotated)
M = np.array(R["box"]["test"]["confusion"]); keep = IDS+[len(M)-1]; M = M[np.ix_(keep, keep)]; s = M.sum(0); P = M/np.where(s == 0, 1, s); lab = [N[i] for i in IDS]+["background"]
fig, ax = plt.subplots(figsize=(6.9, 6.3)); im = ax.imshow(P, cmap="Blues", vmin=0, vmax=1)
ax.set_xticks(range(len(lab))); ax.set_xticklabels(lab, rotation=90, fontsize=7.5); ax.set_yticks(range(len(lab))); ax.set_yticklabels(lab, fontsize=7.5); ax.set_xlabel("Annotated class"); ax.set_ylabel("Predicted class")
for i in range(len(lab)):
    for j in range(len(lab)):
        if P[i, j] >= 0.01: ax.text(j, i, f"{P[i,j]:.2f}", ha="center", va="center", fontsize=5.6, color="white" if P[i, j] > 0.5 else "black")
fig.colorbar(im, ax=ax, fraction=0.04, label="Share of the column"); save(fig, "fig6_confusion_test.png", "confusion_matrix_test.png")
for j in range(len(lab)):
    for i in range(len(lab)):
        if i != j and i < len(IDS) and j < len(IDS) and M[i, j] >= 3: print("confusion", lab[j], "->", lab[i], int(M[i, j]), f"{P[i,j]:.3f}")

# recall per topping: private frames and photographs from other places (public gunkan have no topping label)
T = R["topping"]; I, X = T["internal"], T["real"]; rows = [("Roe", I.get("roe"), X["roe"]), ("Cream", I.get("cream"), None), ("Any topping\n(public)", I.get("public_any"), None), ("Tuna", None, X["tuna"]), ("Other", None, X["other"])]
fig, ax = plt.subplots(figsize=(6.4, 2.8)); w = 0.36
for i, (_, a, b) in enumerate(rows):
    for d, k, col, l in ((a, -1, C[0], "Internal test set"), (b, 1, C[1], "Photographs from other places")):
        if d:
            v = 100*d.get("found", 0)/d["total"]; ax.bar(i+k*w/2, v, w, color=col, label=l if i == 0 else None); ax.text(i+k*w/2, v+2, f"{d.get('found',0)}/{d['total']}", ha="center", fontsize=8)
        else: ax.text(i+k*w/2, 2, "no data", ha="center", fontsize=7.5, color="#666666", rotation=90)
ax.set_xticks(range(len(rows))); ax.set_xticklabels([r[0] for r in rows]); ax.set_xlabel("Topping"); ax.set_ylabel("Recall of gunkan_nori (%)"); ax.set_ylim(0, 112); ax.legend(frameon=False, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, 1.2), ncol=2); save(fig, "fig_topping_recall.png", "topping_recall.png")

# before (E12) and now (E14) on the same new labels, three seeds each
L = lambda n: [json.loads((E/f"{n}_seed{s}.json").read_text()) for s in (42, 123, 2026)]
M2 = [("mAP50 (%)", lambda r: r["box"]["test"]["mAP50"]), ("mAP50-95 (%)", lambda r: r["box"]["test"]["mAP50_95"]), ("F1 (%)", lambda r: r["box"]["test"]["F1"]), ("Exact class counts (%)", lambda r: r["records"]["one_per_source"]["exact_class"]), ("Energy MAE (kcal)", lambda r: r["records"]["one_per_source"]["kcal_mae"])]
fig, ax = plt.subplots(1, 5, figsize=(7.4, 2.7))
for a, (t, f) in zip(ax, M2):
    for i, (n, col) in enumerate((("E12", C[1]), ("E14", C[0]))):
        v = [f(r) for r in L(n)]; m = np.mean(v); a.bar(i, m, 0.62, color=col); a.plot([i]*3, v, "o", ms=3.5, mfc="white", mec="black", mew=0.8); a.text(i, max(v)+(4 if "%" in t else 3), f"{m:.1f}", ha="center", fontsize=8)
    a.set_title(t, fontsize=8); a.set_xticks([0, 1]); a.set_xticklabels(["v11", "v14"], fontsize=8); a.set_ylim(0, 112 if "%" in t else 92)
fig.tight_layout(); save(fig, "fig_before_after_metrics.png")
