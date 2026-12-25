"""Label figure: the same training photographs with the earlier labels (v11) and the piece labels (v14)."""
import re, sys
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, yaml
from PIL import Image
H = Path(__file__).resolve().parent; B = H.parents[2]; D = [B/"data/sushi_v11_16class", B/"data/sushi_v14_relabel"]; N = yaml.safe_load((D[1]/"data.yaml").read_text())["names"]
rd = lambda p: [(int(a[0]), *map(float, a[1:5])) for a in (l.split() for l in p.read_text().splitlines()) if a]
if len(sys.argv) < 2:  # list candidates: training photographs with pairs, most added boxes first
    seen = set()
    for p in sorted((D[1]/"train/labels").glob("public__*.txt")):
        s = re.sub(r"\.rf\..*", "", p.name)
        if s in seen: continue
        seen.add(s); a, b = rd(D[0]/"train/labels"/p.name), rd(p)
        if 3 <= len(b) <= 12 and len(b) >= 1.8*len(a) and len({x[0] for x in b}) > 1: print(len(a), len(b), len({x[0] for x in b}), p.stem)
    sys.exit()
fig, ax = plt.subplots(2, len(sys.argv)-1, figsize=(6.9, 4.9))
for j, s in enumerate(sys.argv[1:]):
    im = Image.open(next((D[1]/"train/images").glob(s+".*"))).convert("RGB"); W, Hh = im.size
    for i, d in enumerate(D):
        a = ax[i, j]; a.imshow(im); a.axis("off"); L = rd(d/"train/labels"/(s+".txt")); a.set_title(f"{'v11' if i == 0 else 'v14'}: {len(L)} boxes", fontsize=9)
        for c, x, y, w, h in L: a.add_patch(plt.Rectangle(((x-w/2)*W, (y-h/2)*Hh), w*W, h*Hh, fill=False, ec="white", lw=3)); a.add_patch(plt.Rectangle(((x-w/2)*W, (y-h/2)*Hh), w*W, h*Hh, fill=False, ec=["#EE7733", "#0077BB"][i], lw=1.6))
fig.tight_layout(pad=0.4, h_pad=1.6); fig.savefig(H/"fig_labels_before_after.png", dpi=300, facecolor="white")
