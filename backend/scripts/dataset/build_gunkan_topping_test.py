#!/usr/bin/env python3
"""Real, openly licensed photographs for the topping test. Boxes were drawn by hand on a 440 x 440 view,
before the v11 models were evaluated. The photographs are never used for training.
They were previously the 'negative' sets of the E11 work, so this is a diagnostic set and not a fresh test."""
import csv, shutil
from pathlib import Path
from PIL import Image
B = Path(__file__).resolve().parents[2]; OUT = B/"data/gunkan_topping_test"
R, O, T = "roe", "other", "tuna"
P = {"real_0001": [(O, 57, 100, 268, 385), (O, 200, 45, 350, 300)], "real_0002": [(O, 55, 48, 342, 375)], "real_0003": [(O, 138, 138, 212, 282), (O, 200, 118, 280, 264)],
     "real_0004": [(T, 65, 60, 310, 415), (T, 250, 110, 378, 375)], "real_0005": [(R, 78, 120, 322, 408), (R, 150, 34, 357, 250)],
     "real_0006": [(O, 75, 140, 255, 428), (O, 185, 112, 366, 388)], "real_0007": [(O, 90, 34, 366, 322)], "real_0008": [(O, 110, 160, 308, 335)],
     "real_0009": [(O, 144, 122, 309, 290)], "real_0010": [(R, 98, 148, 288, 322)], "real_0011": [(O, 74, 98, 345, 440)],
     "real_0012": [(O, 72, 132, 222, 425), (O, 195, 78, 368, 425)], "real_0014": [(O, 183, 112, 360, 430), (O, 125, 70, 246, 300), (O, 26, 12, 160, 245)],
     "real_0015": [(R, 140, 195, 320, 385), (O, 218, 130, 392, 300)], "real_hn_0001": [(O, 28, 165, 305, 402), (O, 220, 135, 415, 342)],
     "real_hn_0002": [(R, 42, 135, 242, 420), (O, 120, 60, 300, 190), (O, 210, 160, 405, 440)], "real_hn_0006": [(R, 134, 158, 350, 420)],
     "real_hn_0007": [(R, 5, 88, 310, 440), (R, 195, 68, 440, 330)], "real_hn_0008": [(R, 122, 95, 220, 354), (R, 197, 40, 280, 300)],
     "real_hn_0023": [(R, 172, 38, 336, 150), (R, 117, 88, 284, 198), (R, 60, 125, 208, 340), (R, 262, 128, 428, 335), (R, 190, 178, 368, 404)],
     "real_hn_0024": [(R, 136, 62, 284, 220)], "real_hn_0025": [(R, 140, 134, 222, 224), (T, 195, 118, 272, 202)]}
NEG = {"real_0013": "nigiri and thin rolls", "real_hn_0003": "sea urchin wrapped in cucumber, no nori", "real_hn_0011": "roe on rice, no nori", "real_hn_0026": "rice with a nori-wrapped piece, no cup"}
UNCLEAR = {"real_hn_0005": "crowded plate, dark pieces cannot be judged"}


def main():
    rows = []
    for g in ("positive", "negative", "unclear"):
        (OUT/g/"images").mkdir(parents=True); (OUT/g/"labels").mkdir()
    for g, names in (("positive", P), ("negative", NEG), ("unclear", UNCLEAR)):
        for n in names:
            src = B/("datasets/gunkan_nori_hard_negative/real" if "_hn_" in n else "datasets/gunkan_nori_expansion/hard_negatives")/f"{n}.jpg"
            shutil.copy2(src, OUT/g/"images"/src.name)
            boxes = names[n] if g == "positive" else []
            (OUT/g/"labels"/f"{n}.txt").write_text("".join(f"13 {(a+c)/880:.6f} {(b+d)/880:.6f} {(c-a)/440:.6f} {(d-b)/440:.6f}\n" for _, a, b, c, d in boxes))
            rows += [[n, g, t, a/440, b/440, c/440, d/440, ""] for t, a, b, c, d in boxes] or [[n, g, "", "", "", "", "", names[n]]]
    csv.writer(open(OUT/"objects.csv", "w", newline="")).writerows([["photo", "group", "topping", "x0", "y0", "x1", "y1", "note"], *rows])


if __name__ == "__main__":
    main()
