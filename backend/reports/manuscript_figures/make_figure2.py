"""Figure 2: two-path workflow (detection experiment, application workflow). Same layout as the
original figure; the last application step is labelled by method name instead of the internal code B2."""
import os
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch
plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["DejaVu Sans"]})
W, H = 2200, 1500  # pixel canvas of the original figure
fig = plt.figure(figsize=(W/300, H/300), dpi=300); ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W); ax.set_ylim(H, 0); ax.axis("off")
EDGE, FILL, DARK, GREY = "#8299A6", "#F5F8F9", "#1F2E38", "#56636B"
def box(x, y, title, sub):
    ax.add_patch(Rectangle((x, y), 982, 218, fc=FILL, ec=EDGE, lw=1.6))
    ax.text(x+37, y+78, title, fontsize=12.5, fontweight="bold", color=DARK, va="center")
    ax.text(x+37, y+155, sub, fontsize=9.5, color=GREY, va="center")
def arrow(x, y0, y1, dashed=False, horizontal=False):
    if horizontal:
        a = FancyArrowPatch((y0, x), (y1, x), arrowstyle="-|>", mutation_scale=14, color=EDGE, lw=1.6, ls=(0, (3, 2)))
    else:
        a = FancyArrowPatch((x, y0), (x, y1), arrowstyle="-|>", mutation_scale=14, color=EDGE, lw=1.6)
    ax.add_patch(a)
ax.text(70, 85, "A  DETECTION EXPERIMENT", fontsize=13, fontweight="bold", color=DARK, va="center")
ax.text(1158, 85, "B  APPLICATION WORKFLOW", fontsize=13, fontweight="bold", color=DARK, va="center")
ax.plot([1100, 1100], [80, 1380], color="#C9D3D8", lw=1.6)
ys = [155, 488, 820, 1153]
L = [("Unified21 v9", "3,231 train · 549 val · 484 test"),
     ("E11-B detector training", "YOLOv8n · 20 epochs · 640 px · batch 16"),
     ("Detection evaluation", "Validation, internal test, negative photos")]
R = [("Plate photograph", "Upload one sushi plate image"),
     ("E11-B inference", "Detect sushi boxes and class labels"),
     ("Object counting", "Count retained boxes by predicted class"),
     ("Recipe energy estimation", "Recipe kcal per piece and plate; JSON/CSV")]
for (t, s), y in zip(L, ys): box(68, y, t, s)
for (t, s), y in zip(R, ys): box(1150, y, t, s)
for y in ys[:2]: arrow(560, y+236, y+310)
for y in ys[:3]: arrow(1640, y+236, y+310)
ax.plot([1065, 1108], [597, 597], color=EDGE, lw=1.6, ls=(0, (3, 2)))
ax.annotate("", xy=(1132, 597), xytext=(1100, 597), arrowprops=dict(arrowstyle="-|>", color=EDGE, lw=1.6, mutation_scale=14))
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figure2_workflow.png")
fig.savefig(out, dpi=300, facecolor="white"); print(out)
