#!/usr/bin/env python3
"""v12 = v11 + close-up views for training. Validation and test images are those of v11 (hard links).

Reason: on photographs from other places a gunkan spans a median of 0.44 of the image side, on the real training images 0.15,
and the only large gunkan in training were synthetic pieces without topping (four scenes).
  zoom_*   square crops around a piece of a real training image, the same number for every class
  paste_*  topped gunkan (six toppings, cut from the syn_hn images of E11) pasted on real training images
The photographs in data/gunkan_topping_test are not read. Also written: valid_zoom, crops of validation images made in the
same way; it is used only to choose between models."""
import os, random
from collections import defaultdict
from pathlib import Path
import cv2, numpy as np
B = Path(__file__).resolve().parents[2]; A = B/"data/sushi_v11_gunkan_unified"; O = B/"data/sushi_v12_closeup"
HN = B/"datasets/gunkan_nori_hard_negative/synthetic/images"
G, PER_CLASS, PER_CLASS_VAL, PASTES = 13, 45, 12, 420
CATS = ["uni", "ikura", "shiroebi", "kobashira", "marinated_squid", "spicy_shrimp"]
# outline of the piece on each reference image, in percent of its width and height (read from a grid)
POLY = {"ikura_1": [(7,57),(12,48),(20,37),(35,31),(52,27),(62,26),(80,28),(90,36),(98,41),(97,60),(97,100),(9,100),(7,70)],
        "ikura_2": [(25,58),(32,47),(45,37),(60,29),(85,27),(100,31),(100,100),(28,100),(25,70)],
        "kobashira_1": [(13,60),(14,50),(25,43),(42,38),(47,31),(60,28),(75,33),(92,36),(97,48),(99,56),(97,100),(15,100)],
        "kobashira_2": [(23,60),(32,45),(45,40),(58,38),(62,29),(88,30),(90,37),(100,39),(100,100),(23,100),(21,70)],
        "marinated_squid_1": [(12,53),(20,45),(40,37),(60,31),(70,29),(73,23),(80,25),(85,32),(96,38),(98,52),(98,100),(13,100)],
        "marinated_squid_2": [(18,62),(25,50),(40,40),(60,33),(75,34),(90,36),(100,41),(100,100),(20,100),(17,70)],
        "shiroebi_1": [(4,62),(8,50),(20,42),(45,36),(55,31),(78,33),(88,41),(100,46),(100,100),(9,100),(8,72)],
        "shiroebi_2": [(21,55),(30,42),(45,37),(60,40),(75,36),(90,42),(100,47),(100,100),(23,100),(21,72)],
        "spicy_shrimp_1": [(11,53),(20,42),(30,33),(50,23),(62,23),(75,29),(92,36),(98,50),(96,62),(97,100),(14,100),(12,60)],
        "spicy_shrimp_2": [(17,55),(28,42),(38,33),(55,27),(68,25),(82,32),(97,40),(100,50),(100,100),(20,100),(16,70)],
        "uni_1": [(5,58),(8,43),(18,31),(40,29),(50,24),(66,26),(72,33),(88,36),(98,53),(97,62),(97,100),(8,100),(5,70)],
        "uni_2": [(28,60),(38,42),(50,30),(70,28),(82,27),(95,31),(100,35),(100,100),(30,100),(28,70)]}


def read(p):
    img = cv2.imdecode(np.fromfile(p, np.uint8), 1); H, W = img.shape[:2]; out = []
    for l in (p.parent.parent/"labels"/(p.stem+".txt")).read_text().splitlines():
        if l.strip(): c, x, y, w, h = map(float, l.split()[:5]); out.append((int(c), (x-w/2)*W, (y-h/2)*H, (x+w/2)*W, (y+h/2)*H))
    return img, out


def save(split, name, img, boxes):
    H, W = img.shape[:2]; cv2.imwrite(str(O/split/"images"/f"{name}.jpg"), img, [cv2.IMWRITE_JPEG_QUALITY, 94])
    (O/split/"labels"/f"{name}.txt").write_text("".join(f"{c} {(a+d)/2/W:.6f} {(b+e)/2/H:.6f} {(d-a)/W:.6f} {(e-b)/H:.6f}\n" for c, a, b, d, e in boxes))


def zoom(split, out, per, rng):
    """Crop of 1.4 to 3.5 box sides. Pieces of which less than 30% stays visible are not labelled."""
    by = defaultdict(list)
    for p in sorted((A/split/"images").iterdir()):
        if p.name.startswith(("syn_", "aug_")): continue
        for l in (A/split/"labels"/(p.stem+".txt")).read_text().splitlines():
            if l.strip(): by[int(l.split()[0])].append((p, l))
    n = 0
    for c, L in sorted(by.items()):
        for p, l in (rng.sample(L, per) if len(L) >= per else rng.choices(L, k=per)):
            img, boxes = read(p); H, W = img.shape[:2]; _, x, y, w, h = map(float, l.split()[:5]); s = min(max(w*W, h*H)*rng.uniform(1.4, 3.5), W, H)
            x0 = min(max(x*W-s*rng.uniform(.35, .65), 0), W-s); y0 = min(max(y*H-s*rng.uniform(.35, .65), 0), H-s); q = 640/s
            crop = cv2.resize(img[int(y0):int(y0+s), int(x0):int(x0+s)], (640, 640), interpolation=cv2.INTER_CUBIC); keep = []
            for k, a, b, d, e in boxes:
                a2, b2, d2, e2 = max(a, x0), max(b, y0), min(d, x0+s), min(e, y0+s)
                if d2 > a2 and e2 > b2 and (d2-a2)*(e2-b2) >= .3*(d-a)*(e-b): keep.append((k, (a2-x0)*q, (b2-y0)*q, (d2-x0)*q, (e2-y0)*q))
            save(out, f"zoom_{c:02d}_{n:04d}", crop, keep); n += 1
    return n


def cutouts():
    """Repeat the seeded geometry of e11_task05_generate_210_hn.py so that the outline follows each generated image."""
    rng = random.Random(1142); out = []
    for i in range(210):
        cat = CATS[i % 6]; k = (i//6) % 2 + 1; P = (np.array(POLY[f"{cat}_{k}"], float)-6)/88*640
        if rng.random() < .5: P[:, 0] = 640-P[:, 0]
        ang, sc, tx, ty = rng.uniform(-12, 12), rng.uniform(.80, 1.08), rng.uniform(-.07*640, .07*640), rng.uniform(-.07*640, .07*640)
        M = cv2.getRotationMatrix2D((320, 320), ang, sc); M[:, 2] += (tx, ty); rng.uniform(.38, .48)  # the strength draw of the generator
        P = np.c_[P, np.ones(len(P))]@M.T; img = cv2.imread(str(HN/f"syn_hn_{i+1:04d}.jpg")); m = np.zeros((640, 640), np.uint8)
        cv2.fillPoly(m, [P.round().astype(np.int32)], 255); x, y, w, h = cv2.boundingRect(m); out.append((cat, img[y:y+h, x:x+w], m[y:y+h, x:x+w]))
    return out


def paste(rng):
    cut = cutouts(); base = [p for p in sorted((A/"train/images").iterdir()) if not p.name.startswith(("syn_", "aug_"))]
    for n in range(PASTES):
        img, boxes = read(rng.choice(base)); img = cv2.resize(img, (640, 640)) if img.shape[:2] == (640, 640) else img; H, W = img.shape[:2]; new = []; cover = np.zeros((H, W), bool)
        for _ in range(rng.choice((1, 1, 2, 3))):
            _, c, m = cut[rng.randrange(len(cut))]; q = rng.uniform(.18, .6)*min(H, W)/max(c.shape[:2]); ar = rng.uniform(.85, 1.1)
            w, h = max(8, int(c.shape[1]*q*ar)), max(8, int(c.shape[0]*q)); w, h = min(w, W-1), min(h, H-1); x, y = rng.randrange(W-w), rng.randrange(H-h)
            if cover[y:y+h, x:x+w].mean() > .15: continue
            c = cv2.resize(c, (w, h), interpolation=cv2.INTER_AREA); m = cv2.resize(m, (w, h)); hard = m > 127
            if rng.random() < .5: c, m, hard = c[:, ::-1], m[:, ::-1], hard[:, ::-1]
            f = cv2.GaussianBlur(m, (0, 0), max(1, w/120))[..., None]/255.; c = np.clip(c*rng.uniform(.7, 1.2)+rng.uniform(-12, 12), 0, 255)
            img[y:y+h, x:x+w] = (img[y:y+h, x:x+w]*(1-f)+c*f).astype(np.uint8); cover[y:y+h, x:x+w] |= hard; new.append((G, x, y, x+w, y+h))
        keep = [b for b in boxes if cover[int(b[2]):int(b[4])+1, int(b[1]):int(b[3])+1].mean() < .5]
        save("train", f"paste_{n:04d}", img, keep+new)


def main():
    assert not O.exists(), O
    for s in ("train", "valid", "test_internal"):
        for k in ("images", "labels"):
            (O/s/k).mkdir(parents=True)
            for p in (A/s/k).iterdir():
                if p.is_file(): os.link(p, O/s/k/p.name)
    for k in ("images", "labels"): (O/"valid_zoom"/k).mkdir(parents=True)
    (O/"data.yaml").write_text((A/"data.yaml").read_text())
    print("zoom train", zoom("train", "train", PER_CLASS, random.Random(12))); print("zoom valid", zoom("valid", "valid_zoom", PER_CLASS_VAL, random.Random(13)))
    paste(random.Random(14)); print("train images", len(list((O/"train/images").iterdir())))


if __name__ == "__main__":
    main()
