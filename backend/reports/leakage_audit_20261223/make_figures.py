"""Build figures from existing weights (evaluation only, no training) and CSV artifacts.
Evaluates seed-42 C0, C1 and baseline E11-B on test_internal with the same protocol (conf 0.001, IoU 0.6)
to obtain raw confusion matrices and curves; asserts they reproduce metrics_comparison.csv."""
import csv, json, collections
from pathlib import Path
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from ultralytics import YOLO

B = Path("/run/media/salahudin/New Volume/github/analisi_for_research_2/backend")
REP = B / "reports/leakage_audit_20261223"; FIG = REP / "figures"; FIG.mkdir(exist_ok=True)
V10 = str(B / "data/sushi_v10_gap30_split/data.yaml")
W = {"E11-B baseline (v9)": B / "runs/sushi/E11_B_hard_negative_200/weights/best.pt",
     "C0 seed 42 (v9)": B / "runs/sushi_revised/C0_scratch_v9/weights/best.pt",
     "C1 seed 42 (v10)": B / "runs/sushi_revised/C1_scratch_v10/weights/best.pt"}
ref = {r["model"]: r for r in csv.DictReader(open(REP / "metrics_comparison.csv"))}
KEY = {"E11-B baseline (v9)": "A_E11B_baseline_v9", "C0 seed 42 (v9)": "C0_scratch_v9", "C1 seed 42 (v10)": "C1_scratch_v10"}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False, "savefig.dpi": 300, "savefig.bbox": "tight"})
CB = {"E11-B baseline (v9)": "#BBBBBB", "C0 seed 42 (v9)": "#0077BB", "C1 seed 42 (v10)": "#EE7733"}
res = {}
for name, w in W.items():
    r = YOLO(str(w)).val(data=V10, split="test", imgsz=640, batch=16, conf=0.001, iou=0.6, workers=0, device=0, plots=True, verbose=False, project=str(B/"runs/sushi_revised/_figtmp"), name="x", exist_ok=True)
    assert abs(float(r.box.map50) - float(ref[KEY[name]]["map50"])) < 2e-4, (name, r.box.map50)
    res[name] = dict(r=r, names=r.names, cm=r.confusion_matrix.matrix.copy(), px=np.array(r.box.px), py=np.array(r.box.prec_values), f1=np.array(r.box.f1_curve), ci=list(r.box.ap_class_index))
names = res["C1 seed 42 (v10)"]["names"]; nc = len(names)
short = lambda s: s.replace("_nigiri", "_ng").replace("_gunkan", "_gk")
# Fig: confusion matrices (counts normalised by true class = column in Ultralytics matrix)
for name in ("C0 seed 42 (v9)", "C1 seed 42 (v10)"):
    m = res[name]["cm"].astype(float); col = m.sum(0, keepdims=True); n = m / np.where(col == 0, 1, col)
    fig, ax = plt.subplots(figsize=(8.2, 7.4)); im = ax.imshow(n, cmap="Blues", vmin=0, vmax=1)
    labs = [short(names[i]) for i in range(nc)] + ["background"]
    ax.set_xticks(range(nc+1)); ax.set_xticklabels(labs, rotation=90, fontsize=6.5); ax.set_yticks(range(nc+1)); ax.set_yticklabels(labs, fontsize=6.5)
    ax.set_xlabel("True class"); ax.set_ylabel("Predicted class")
    for i in range(nc+1):
        for j in range(nc+1):
            if n[i, j] >= 0.01: ax.text(j, i, f"{n[i,j]:.2f}".lstrip("0") if n[i,j] < 1 else "1", ha="center", va="center", fontsize=5, color="white" if n[i, j] > 0.5 else "black")
    fig.colorbar(im, ax=ax, fraction=0.04, label="Share of true instances")
    tag = "c0" if name.startswith("C0") else "c1"; fig.savefig(FIG / f"fig_confusion_{tag}_seed42.png"); plt.close(fig)
# Fig: PR and F1 curves (mean over classes with test instances)
valid = [c for c in res["C1 seed 42 (v10)"]["ci"]]
fig, ax = plt.subplots(1, 2, figsize=(8.2, 3.4))
for name in W:
    d = res[name]; idx = [k for k, c in enumerate(d["ci"]) if c in valid]
    ax[0].plot(np.linspace(0, 1, d["py"].shape[1]), d["py"][idx].mean(0), color=CB[name], lw=1.6, label=name)
    ax[1].plot(d["px"], d["f1"][idx].mean(0), color=CB[name], lw=1.6, label=name)
ax[0].set(xlabel="Recall", ylabel="Precision (mean over 20 classes)", xlim=(0, 1), ylim=(0, 1.02)); ax[1].set(xlabel="Confidence threshold", ylabel="F1 (mean over 20 classes)", xlim=(0, 1), ylim=(0, 1.02))
ax[0].legend(fontsize=7, loc="lower left"); fig.tight_layout(); fig.savefig(FIG / "fig_pr_f1_curves_seed42.png"); plt.close(fig)
# Fig: class distribution
R = {c: json.loads(Path(REP / "split_distribution_report.md").read_text() and "{}") for c in []}
dist = collections.OrderedDict()
for line in (REP / "split_distribution_report.md").read_text().splitlines():
    p = [x.strip() for x in line.split("|")]
    if len(p) >= 8 and p[1].isdigit(): dist[int(p[1])] = (p[2], *[int(x.replace(".", "")) for x in p[3:7]])
ids = list(dist); y = np.arange(len(ids)); h = 0.2
fig, ax = plt.subplots(figsize=(7.2, 6.2))
for k, (lab, col) in enumerate((("Train v9", "#BBBBBB"), ("Train v10", "#0077BB"), ("Validation", "#009988"), ("Test", "#EE7733"))):
    ax.barh(y + (k-1.5)*h, [dist[i][1+k] for i in ids], h, label=lab, color=col)
ax.set_yticks(y); ax.set_yticklabels([f"{i} {dist[i][0]}" for i in ids], fontsize=7); ax.invert_yaxis(); ax.set_xscale("symlog", linthresh=10)
ax.set_xlabel("Annotated boxes (symlog scale)"); ax.legend(fontsize=7, loc="upper center", bbox_to_anchor=(0.5, -0.08), ncol=4, frameon=False); fig.savefig(FIG / "fig_class_distribution.png"); plt.close(fig)
# Fig: per-class C0 vs C1 over 3 seeds, and per-seed metrics
pc = collections.defaultdict(dict)
for r in csv.DictReader(open(REP / "per_class_metrics.csv")):
    if r["model"] in ("C0_scratch_v9", "C1_scratch_v10"): pc[r["class_name"]][(r["model"][:2], 42)] = (int(r["n_instances"]), float(r["ap50_95"]))
for r in csv.DictReader(open(REP / "multi_seed_per_class.csv")): pc[r["class_name"]][(r["model"][:2], int(r["seed"]))] = (int(r["n_instances"]), float(r["ap50_95"]))
S = [42, 123, 2026]; rows = []
for c, d in pc.items():
    n = d[("C0", 42)][0]
    if n: rows.append((c, n, [d[("C1", s)][1] - d[("C0", s)][1] for s in S]))
rows.sort(key=lambda x: np.mean(x[2]))
fig, ax = plt.subplots(figsize=(7.2, 5.6)); yy = np.arange(len(rows))
ax.barh(yy, [np.mean(r[2]) for r in rows], color="#9AC3DC", height=0.6)
for k, s in enumerate(S): ax.scatter([r[2][k] for r in rows], yy, s=14, label=f"seed {s}", marker="osd"[k], zorder=3, color=["#0077BB", "#EE7733", "#009988"][k])
ax.axvline(0, color="black", lw=0.8); ax.set_yticks(yy); ax.set_yticklabels([f"{r[0]} (n={r[1]})" for r in rows], fontsize=7)
ax.set_xlabel("Change in mAP50-95, C1 (v10) minus C0 (v9)"); ax.legend(fontsize=7, loc="lower right"); fig.savefig(FIG / "fig_per_class_delta_3seeds.png"); plt.close(fig)
M = {}
for r in csv.DictReader(open(REP / "metrics_comparison.csv")):
    if r["model"][:2] in ("C0", "C1"): M[(r["model"][:2], 42)] = r
for r in csv.DictReader(open(REP / "multi_seed_metrics.csv")): M[(r["model"][:2], int(r["seed"]))] = r
fig, ax = plt.subplots(1, 3, figsize=(8.2, 3.0))
for a, (k, lab) in zip(ax, (("f1", "F1"), ("map50", "mAP50"), ("map50_95", "mAP50-95"))):
    for x, c in enumerate(("C0", "C1")):
        v = [float(M[(c, s)][k]) for s in S]; a.scatter([x]*3, v, color=["#0077BB", "#EE7733"][x], s=22, zorder=3)
        a.hlines(np.mean(v), x-0.25, x+0.25, color="black", lw=1.2)
    for s in S: a.plot([0, 1], [float(M[("C0", s)][k]), float(M[("C1", s)][k])], color="#888888", lw=0.7)
    a.set_xticks([0, 1]); a.set_xticklabels(["C0 (v9)", "C1 (v10)"]); a.set_ylabel(lab)
fig.tight_layout(); fig.savefig(FIG / "fig_c0_c1_per_seed.png"); plt.close(fig)
print("OK", sorted(p.name for p in FIG.iterdir()))
