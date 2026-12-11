"""Check aburi_salmon_nigiri (class 11) vs aburi_salmon_nigiri_mayo (class 12) labels.

Mayonnaise share = fraction of pale-yellow pixels (OpenCV HSV: 14<=H<=30, S>=50, V>=150)
in the central 60% of each annotated box, resized to 120x120. Sharpness = variance of
the Laplacian of that crop. Threshold 0.15 is calibrated on the internal test split.
Run with backend/Env/bin/python from the repository root.
"""
import os, json, cv2, numpy as np
D = "backend/data/sushi_v9_hard_negative_curated"
OUT = os.path.dirname(os.path.abspath(__file__))
rows = []
for split in ["train", "valid", "test_internal"]:
    for f in sorted(os.listdir(f"{D}/{split}/labels")):
        if not f.startswith("private__"):
            continue
        img = None
        for line in open(f"{D}/{split}/labels/{f}"):
            p = line.split()
            if not p or int(p[0]) not in (10, 11):
                continue
            if img is None:
                img = cv2.imread(f"{D}/{split}/images/{f[:-4]}.jpg")
            h, w = img.shape[:2]
            x, y, bw, bh = map(float, p[1:5])
            c = img[max(int((y - bh * .3) * h), 0):int((y + bh * .3) * h), max(int((x - bw * .3) * w), 0):int((x + bw * .3) * w)]
            if c.size == 0:
                continue
            c = cv2.resize(c, (120, 120))
            sharp = float(cv2.Laplacian(cv2.cvtColor(c, cv2.COLOR_BGR2GRAY), cv2.CV_64F).var())
            hsv = cv2.cvtColor(c, cv2.COLOR_BGR2HSV).astype(int)
            mayo = float(((hsv[..., 0] >= 14) & (hsv[..., 0] <= 30) & (hsv[..., 1] >= 50) & (hsv[..., 2] >= 150)).mean())
            rows.append(dict(split=split, file=f, class_1based=int(p[0]) + 1, sharpness=round(sharp, 2), mayo_share=round(mayo, 4)))
summary = {}
for split in ["train", "valid", "test_internal"]:
    for k in (11, 12):
        m = np.array([r["mayo_share"] for r in rows if r["split"] == split and r["class_1based"] == k and r["sharpness"] >= 8])
        summary[f"{split}_class{k}"] = dict(n_sharp=int(len(m)), above_0_15=int((m > 0.15).sum()))
json.dump(dict(summary=summary, rows=rows), open(f"{OUT}/results.json", "w"), indent=1)
print(json.dumps(summary, indent=1))
