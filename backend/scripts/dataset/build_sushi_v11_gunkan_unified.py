#!/usr/bin/env python3
"""Build Unified v11 from v9 (v9 is only read).

Rules, fixed before labelling:
  gunkan_nori (13) = rice in a nori cup, whatever the topping. Old classes 1, 12, 20 are merged into 13;
  their IDs stay reserved so no other class ID changes.
  syn_hn_* images (topped gunkan with empty labels) are left out.
  Training images are those of the gap-30 split v10. Validation and test keep the same photographs.
  Every correction below was decided by looking at the image. Model boxes were used only as box proposals.
  A piece with only a sliver left at the image border is not labelled.
With --no-gap DIR it builds the comparison set: same labels, validation and test, but training frames near
the evaluation blocks are kept (used only to measure the effect of the gap).
Writes images, labels, data.yaml, change_log.csv and source checksums."""
import csv, hashlib, json, re, shutil, sys
from pathlib import Path

B = Path(__file__).resolve().parents[2]
SRC, V10, OUT = B/"data/sushi_v9_hard_negative_curated", B/"data/sushi_v10_gap30_split", B/"data/sushi_v11_gunkan_unified"
CAND = json.load(open(B/"reports/gunkan_nori_audit_20261223/candidate_boxes.json"))["cand"]
MERGE = {1: "capelin_roe_gunkan", 12: "corn_mayo_gunkan", 20: "tobiko_gunkan"}

# candidate indices accepted as missing gunkan boxes after visual review
ACCEPT = {6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 27, 28, 35, 36, 37, 38,
          45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 72, 73, 74, 75,
          76, 78, 79, 80, 81, 82, 83, 84, 85, 86, 87, 88, 90, 91, 92, 93,
          97, 98, 99, 102, 103, 104, 105, 106, 107, 108, 116,
          134, 136, 137, 138, 139, 140, 141, 142, 143}
UNION = "IMG_4765"  # public labels use one box per plate of two pieces
# boxes drawn by hand: (frame, file suffix, side of the reference view, boxes in its pixels)
MANUAL = [("0048", "16070", 360, [(280, 150, 360, 210)]), ("0048", "d32e0", 360, [(128, 22, 180, 88)]), ("0048", "346b3", 360, [(15, 188, 95, 244)]),
          ("0050", "4fa9a", 360, [(86, 44, 195, 100)]), ("0050", "18c0a", 360, [(228, 42, 325, 95)]), ("0050", "89227", 360, [(248, 88, 300, 158)]),
          ("0109", "a90fb", 360, [(40, 76, 96, 138)]), ("0109", "ed16b", 360, [(266, 74, 320, 138)]),
          ("0117", "34b96", 360, [(268, 34, 328, 98)]), ("0117", "b2925", 360, [(285, 10, 350, 78)]), ("0117", "8794b", 360, [(284, 46, 342, 110)]),
          ("0077", "93634", 360, [(34, 142, 104, 188)]),
          ("0156", "064ea", 360, [(212, 308, 274, 360)]), ("0156", "1d473", 360, [(114, 290, 166, 356)]),
          ("0480", "f1bf6", 360, [(86, 54, 148, 144)]), ("0480", "36e4a", 360, [(82, 54, 146, 154)]),
          ("0482", "317d0", 640, [(39, 499, 114, 580), (78, 505, 179, 592)]), ("0482", "93def", 640, [(457, 0, 526, 89), (474, 38, 547, 146)]),
          ("0482", "7f5db", 640, [(21, 117, 141, 188), (0, 146, 90, 209)])]
# extra decisions for training frames that exist only in the no-gap comparison set
ACCEPT_NOGAP = {19, 20, 21, 22, 23, 24, 25}
MANUAL += [("0029", "37071", 300, [(105, 20, 212, 58)]), ("0029", "0557a", 300, [(240, 132, 300, 212)]), ("0029", "d38e7", 300, [(250, 100, 284, 185)]),
           ("0034", "9a73d", 300, [(46, 226, 150, 272)]), ("0034", "d1a4c", 300, [(212, 154, 252, 226)]), ("0034", "c573c", 300, [(80, 220, 168, 262)]),
           ("0037", "5f527", 300, [(205, 144, 288, 190)]), ("0037", "3c09e", 300, [(130, 192, 170, 266)]), ("0037", "ca124", 300, [(60, 110, 136, 158)]),
           ("0043", "524f6", 300, [(55, 88, 96, 153)]), ("0043", "a8987", 300, [(114, 215, 190, 256)]), ("0043", "fed03", 300, [(105, 42, 202, 88)]),
           ("0461", "ea969", 360, [(150, 292, 262, 326), (146, 314, 258, 350)]), ("0461", "8f291", 360, [(300, 158, 334, 228), (314, 176, 350, 253)]),
           ("0461", "b854c", 360, [(0, 128, 50, 210)])]
# salmon nigiri with mayonnaise labelled gunkan_nori in frames 38-40: centre of the wrong box
SALMON_AS_GUNKAN = {"4cea5": (.237, .613), "b4bca": (.603, .21), "7d4d6": (.193, .39), "f6ab5": (.603, .21), "a1f63": (.203, .457), "0d03f": (.757, .327), "dc611": (.603, .21)}
NOGAP = "--no-gap" in sys.argv
if NOGAP:
    OUT = Path(sys.argv[-1]).resolve(); ACCEPT |= ACCEPT_NOGAP
WRONG_CLASS = {"IMG_4263": (6, 13, "two capelin roe gunkan labelled as shrimp nigiri"), "IMG_5968": (6, 13, "two capelin roe gunkan labelled as shrimp nigiri"),
               "IMG_5979": (8, 13, "two capelin roe gunkan labelled as tilapia nigiri"), "IMG_4625": (1, 6, "shrimp nigiri labelled as capelin roe gunkan")}


def read(p):
    return [(int(l.split()[0]), *map(float, l.split()[1:])) for l in p.read_text().splitlines() if l.strip()]


def iou(a, b):
    a, b = [(x-w/2, y-h/2, x+w/2, y+h/2) for x, y, w, h in (a, b)]
    i = max(0, min(a[2], b[2])-max(a[0], b[0]))*max(0, min(a[3], b[3])-max(a[1], b[1]))
    return i/((a[2]-a[0])*(a[3]-a[1])+(b[2]-b[0])*(b[3]-b[1])-i)


def cxcywh(x0, y0, x1, y1):
    return (x0+x1)/2, (y0+y1)/2, x1-x0, y1-y0


log = []


def corrected(split, name, labels):
    out, frame = [], re.search(r"Pro_(\d+)_", name)
    wrong = next((v for k, v in WRONG_CLASS.items() if k in name), None)
    for c, *b in labels:
        new, why = c, ""
        if wrong and c == wrong[0] and (wrong[1] == 13 or c == 1):
            new, why = wrong[1], wrong[2]
        elif c in MERGE:
            new, why = 13, f"merge {MERGE[c]} into gunkan_nori"
        elif c == 10 and frame and int(frame[1]) <= 116:
            new, why = 11, "same salmon piece with a mayonnaise pattern; label alternated between two classes"
        elif c == 13 and frame and frame[1] in ("0038", "0039", "0040") and (k := SALMON_AS_GUNKAN.get(Path(name).stem[-5:])) and abs(k[0]-b[0])+abs(k[1]-b[1]) < .08:
            new, why = 11, "salmon nigiri with mayonnaise labelled as gunkan_nori"
        if new != c:
            log.append([split, name, "merge" if why.startswith("merge") else "class_change", c, new, *[round(v, 5) for v in b], why])
        out.append((new, *b))
    add = [cxcywh(*[min(1, max(0, v)) for v in CAND[i][4]]) for i in ACCEPT if CAND[i][1] == name]
    man = [m for m in MANUAL if frame and frame[1] == m[0] and Path(name).stem.endswith(m[1])]
    if man:  # hand-drawn boxes replace proposals
        add = [cxcywh(*[v/man[0][2] for v in b]) for b in man[0][3]]
    if UNION in name and len(add) > 1:
        e = [(x-w/2, y-h/2, x+w/2, y+h/2) for x, y, w, h in add]
        add = [cxcywh(min(a[0] for a in e), min(a[1] for a in e), max(a[2] for a in e), max(a[3] for a in e))]
    for b in add:
        assert all(o[0] != 13 or iou(b, o[1:]) < .5 for o in out), name
        out.append((13, *b))
        log.append([split, name, "add_box", "", 13, *[round(v, 5) for v in b], "gunkan visible without a box; "+("drawn by hand" if man else "proposal checked by eye")])
    return out


def main():
    assert not OUT.exists(), f"{OUT} exists; refusing to overwrite"
    sums, cache = [], {}
    keep = {p.name for p in (V10/"train/images").iterdir() if not p.name.startswith("syn_hn_")}
    for split in ("train", "valid", "test_internal"):
        (OUT/split/"images").mkdir(parents=True); (OUT/split/"labels").mkdir()
        names = sorted(p.name for p in (SRC/split/"images").iterdir())
        if split == "train" and NOGAP:
            names = [n for n in names if not n.startswith("syn_hn_")]
        elif split == "train":
            names = [n for n in names if n in keep]
        for n in sorted(names, key=lambda n: n.startswith("aug_")):  # originals first
            lp = SRC/split/"labels"/(Path(n).stem+".txt"); lab = read(lp)
            m = re.match(r"aug_(hflip|bright_up|bright_down)_(.+)", n)
            base = m and m[2]
            if base in cache:
                flip = m[1] == "hflip"; raw, fixed = cache[base]
                t = lambda L: [(c, (1-x if flip else x), y, w, h) for c, x, y, w, h in L]
                assert len(raw) == len(lab) and all(a[0] == b[0] and max(abs(p-q) for p, q in zip(a[1:], b[1:])) < 2e-3 for a, b in zip(t(raw), lab)), n
                new = t(fixed)
                if fixed != raw:
                    log.append([split, n, "augmented_copy", "", "", "", "", "", "", f"label rebuilt from {base}"])
            else:
                new = corrected(split, n, lab); cache[n] = (lab, new)
            shutil.copy2(SRC/split/"images"/n, OUT/split/"images"/n)
            (OUT/split/"labels"/(Path(n).stem+".txt")).write_text("".join(f"{c} {x:.9f} {y:.9f} {w:.9f} {h:.9f}\n" for c, x, y, w, h in new))
            sums.append((hashlib.sha256(lp.read_bytes()).hexdigest(), f"{split}/labels/{lp.name}"))
    used = {r[1] for r in log if r[2] == "add_box"}
    miss = [i for i in ACCEPT if CAND[i][1] not in used]; assert not miss, miss
    y = (SRC/"data.yaml").read_text().replace("backend/data/sushi_v9_hard_negative_curated", str(OUT))
    for k, v in MERGE.items():
        y = y.replace(f"  {k}: {v}", f"  {k}: reserved_{k}")
    (OUT/"data.yaml").write_text(y)
    csv.writer(open(OUT/"change_log.csv", "w", newline="")).writerows([["split", "image", "change", "old_class", "new_class", "x", "y", "w", "h", "reason"], *log])
    (OUT/"source_v9_label_sha256.txt").write_text("".join(f"{a}  {b}\n" for a, b in sums))


if __name__ == "__main__":
    main()
