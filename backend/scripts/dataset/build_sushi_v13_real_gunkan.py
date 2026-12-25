#!/usr/bin/env python3
"""v13 = v12 + real side views of topped gunkan from Wikimedia Commons (sources and licenses: datasets/gunkan_real_train/sources.csv).
  train       40 random views of each of five photographs (01, 03, 05, 06, 11) and of one piece without nori (08, no label)
  valid_real  three photographs from other places (02, 04, 07) and one piece without nori (09); used only to choose a model
Photograph 10 is a drawing and is left out. The split was fixed before any v13 model was trained.
None of these files is in data/gunkan_topping_test. Boxes are percent of the image, drawn on a grid and checked by eye."""
import os, random
from pathlib import Path
import cv2, numpy as np
B = Path(__file__).resolve().parents[2]; A = B/"data/sushi_v12_closeup"; O = B/"data/sushi_v13_real_gunkan"; S = B/"datasets/gunkan_real_train/images"
BOX = {"01": [(32.5,29,60.5,66),(37.5,14,66,50)], "02": [(33,26,70.5,79.5),(29,3,66,42)], "03": [(37.5,27,84,82),(12,17,46,70),(43,21.5,85,46)],
       "04": [(17.5,48,46,83),(31,39,56,72),(46,29,70,61),(59,18,86,50)], "05": [(39,17,73,59),(31.5,3,58,45)], "06": [(43,17,70,58),(30.5,3,64,43)],
       "07": [(22,0,83.5,97)], "08": [], "09": [], "11": [(36,17,84,77),(13,18,42,67)]}
TRAIN, VALID, VIEWS = ("01", "03", "05", "06", "11", "08"), ("02", "04", "07", "09"), 40


def view(img, boxes, rng):
    """Random zoom (0.35 to 1.6), shift, rotation up to 12 degrees, flip and light change on a 640 px canvas."""
    H, W = img.shape[:2]; q = 640/max(H, W)*rng.uniform(.35, 1.6); M = cv2.getRotationMatrix2D((W/2, H/2), rng.uniform(-12, 12), q)
    cx, cy = (np.mean([[(b[0]+b[2])/2, (b[1]+b[3])/2] for b in boxes], 0) if boxes else (W/2, H/2)); c = M@(cx, cy, 1)
    M[:, 2] += np.array([320+rng.uniform(-130, 130), 320+rng.uniform(-130, 130)])-c
    out = cv2.warpAffine(img, M, (640, 640), flags=cv2.INTER_AREA if q < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=(114,)*3)
    out = np.clip(out*rng.uniform(.7, 1.25)+rng.uniform(-15, 15), 0, 255).astype(np.uint8); L = []
    for a, b, d, e in boxes:
        # a rounded outline, not the rotated corners, so that the box stays tight
        t = np.linspace(0, 2*np.pi, 60); P = np.c_[(a+d)/2+(d-a)/2*np.sign(np.cos(t))*abs(np.cos(t))**.6, (b+e)/2+(e-b)/2*np.sign(np.sin(t))*abs(np.sin(t))**.6, np.ones(60)]@M.T
        x0, y0 = P.min(0); x1, y1 = P.max(0); f = (x1-x0)*(y1-y0); x0, y0, x1, y1 = np.clip([x0, y0, x1, y1], 0, 640)
        if x1 > x0 and y1 > y0 and (x1-x0)*(y1-y0) >= .3*f: L.append((x0, y0, x1, y1))
    if rng.random() < .5: out = out[:, ::-1]; L = [(640-c, b, 640-a, d) for a, b, c, d in L]
    return out, L


def save(split, name, img, L):
    H, W = img.shape[:2]; cv2.imwrite(str(O/split/"images"/f"{name}.jpg"), img, [cv2.IMWRITE_JPEG_QUALITY, 94])
    (O/split/"labels"/f"{name}.txt").write_text("".join(f"13 {(a+c)/2/W:.6f} {(b+d)/2/H:.6f} {(c-a)/W:.6f} {(d-b)/H:.6f}\n" for a, b, c, d in L))


def main():
    assert not O.exists(), O
    for s in ("train", "valid", "valid_zoom", "test_internal"):
        for k in ("images", "labels"):
            (O/s/k).mkdir(parents=True)
            for p in (A/s/k).iterdir():
                if p.is_file(): os.link(p, O/s/k/p.name)
    for k in ("images", "labels"): (O/"valid_real"/k).mkdir(parents=True)
    (O/"data.yaml").write_text((A/"data.yaml").read_text().replace(str(B/"data/sushi_v11_gunkan_unified"), str(O))); rng = random.Random(15)
    for k in TRAIN+VALID:
        img = cv2.imread(str(S/f"com_{k}.jpg")); H, W = img.shape[:2]; L = [(a*W/100, b*H/100, c*W/100, d*H/100) for a, b, c, d in BOX[k]]
        if k in VALID: save("valid_real", f"com_{k}", img, L); continue
        for n in range(VIEWS): save("train", f"com_{k}_{n:02d}", *view(img, L, rng))
    print("train images", len(list((O/"train/images").iterdir())))


if __name__ == "__main__":
    main()
