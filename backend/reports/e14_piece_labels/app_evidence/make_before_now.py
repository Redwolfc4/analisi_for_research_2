"""Before (E12) and now (E14) on two test photographs, from the stored API responses of both backends."""
import json
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
H = Path(__file__).resolve().parent; B = H.parents[2]; GT = json.loads((H.parent/"evaluation/new/E14_seed42.json").read_text())["records"]["images"]
fig, ax = plt.subplots(2, 2, figsize=(6.9, 7.5))
for i, n in enumerate(("4505", "4504")):
    im = Image.open(H/n/"photo.jpg").convert("RGB"); g = next(v for k, v in GT.items() if f"IMG_{n}_JPG" in k and k.startswith("public"))
    for j, (w, t, c) in enumerate((("before", "Before (E12)", "#EE7733"), ("now", "Now (E14)", "#0077BB"))):
        r = json.loads((H/n/f"api_{w}.json").read_text()); a = ax[i, j]; a.imshow(im); a.axis("off"); s = r["summary"]
        for d in r["detections"]:
            x, y, X, Y = d["bbox"]
            for col, lw in (("white", 3), (c, 1.6)): a.add_patch(plt.Rectangle((x, y), X-x, Y-y, fill=False, ec=col, lw=lw))
        a.set_title(f"{t}: {s['total_pieces_detected']} pieces, {s['total_estimated_kcal']:.2f} kcal\n(annotation: {g['n_gt']} pieces, {g['kcal_gt']:.2f} kcal)", fontsize=8.5)
fig.tight_layout(pad=0.5, h_pad=1.2); fig.savefig(H/"fig_before_now_app.png", dpi=300, facecolor="white")
