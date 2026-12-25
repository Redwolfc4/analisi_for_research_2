"""Manuscript v10: workflow, upload page with the photograph to be uploaded, and the result page. Usage: make_figures_v10.py SCREENSHOT_DIR OUT_DIR"""
import sys
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
import make_figures as F
S, O = map(Path, sys.argv[1:3])
def row(files, titles, out, W=6.9):
    I = [Image.open(f).convert("RGB") for f in files]; r = [i.width/i.height for i in I]; g = 0.12; h = (W-g*(len(I)-1))/sum(r); H = h+0.24; fig = plt.figure(figsize=(W, H)); x = 0
    for i, q, t in zip(I, r, titles):
        ax = fig.add_axes([x/W, 0, q*h/W, h/H]); ax.imshow(i); ax.axis("off"); ax.set_title(t, fontsize=9, fontweight="bold", loc="left", pad=4); x += q*h+g
    fig.savefig(O/out, dpi=400, facecolor="white"); plt.close(fig)
row([S/"app_a_upload.png", F.HERE/"golden_plate_0344.jpg"], ["(a) Upload page", "(b) Photograph to be uploaded"], "fig_upload.png")
row([S/"app_b_detections.png", S/"app_c_summary.png"], ["(a) Detected pieces", "(b) Plate summary and energy by class"], "fig_result.png")
