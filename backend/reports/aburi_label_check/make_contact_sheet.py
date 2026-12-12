"""Contact sheet for the visual check of aburi labels: validation crops labelled aburi_salmon_nigiri (class 11)
that pass the sharpness filter, with sharp test crops of both classes as references. Run from the repository root."""
import os, json, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
D = "backend/data/sushi_v9_hard_negative_curated"; OUT = os.path.dirname(os.path.abspath(__file__))
rows = json.load(open(f"{OUT}/results.json"))["rows"]
def crop(split, f, cls0):
    img = cv2.imread(f"{D}/{split}/images/{f[:-4]}.jpg"); h, w = img.shape[:2]
    for line in open(f"{D}/{split}/labels/{f}"):
        p = line.split()
        if p and int(p[0]) == cls0: yield img, h, w, list(map(float, p[1:5]))
def tile(split, r, size=190):
    cls0 = r["class_1based"] - 1; best = None
    for img, h, w, (x, y, bw, bh) in crop(split, r["file"], cls0):
        c = img[max(int((y - bh * .3) * h), 0):int((y + bh * .3) * h), max(int((x - bw * .3) * w), 0):int((x + bw * .3) * w)]
        if c.size == 0: continue
        c120 = cv2.resize(c, (120, 120)); s = round(float(cv2.Laplacian(cv2.cvtColor(c120, cv2.COLOR_BGR2GRAY), cv2.CV_64F).var()), 2)
        if abs(s - r["sharpness"]) < 0.01:
            m = 0.15
            x0, x1 = max(int((x - bw/2 - bw*m) * w), 0), min(int((x + bw/2 + bw*m) * w), w)
            y0, y1 = max(int((y - bh/2 - bh*m) * h), 0), min(int((y + bh/2 + bh*m) * h), h)
            best = cv2.resize(img[y0:y1, x0:x1], (size, size), interpolation=cv2.INTER_CUBIC)
    return Image.fromarray(cv2.cvtColor(best, cv2.COLOR_BGR2RGB)) if best is not None else None
sharp = lambda split, k: sorted([r for r in rows if r["split"] == split and r["class_1based"] == k and r["sharpness"] >= 8], key=lambda r: -r["sharpness"])
sections = [
 ("A. Validation, labelled aburi_salmon_nigiri (class 11, plain): all %d sharp crops", sharp("valid", 11), "valid"),
 ("B. Test, labelled aburi_salmon_nigiri (class 11, plain): 6 sharpest crops (reference)", sharp("test_internal", 11)[:6], "test_internal"),
 ("C. Test, labelled aburi_salmon_nigiri_mayo (class 12): 6 sharpest crops (reference)", sharp("test_internal", 12)[:6], "test_internal")]
F = lambda s, b=False: ImageFont.truetype("/usr/share/fonts/TTF/DejaVuSans%s.ttf" % ("-Bold" if b else ""), s)
try: F(12)
except Exception: F = lambda s, b=False: ImageFont.load_default()
T, PAD, COLS = 190, 10, 6; W = COLS * (T + PAD) + PAD; H = 70; blocks = []
for title, rs, split in sections:
    n = len(rs); nrows = (n + COLS - 1) // COLS
    blocks.append((title % n if "%d" in title else title, rs, split, nrows)); H += 44 + nrows * (T + 34 + PAD)
sheet = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(sheet)
d.text((PAD, 12), "Visual check of aburi labels (E11-B dataset Unified21 v9)", fill="#1f2e38", font=F(18, True))
d.text((PAD, 40), "Question: does the plain label hold? A mayonnaise drizzle appears as pale-yellow zig-zag lines on the salmon.", fill="#56636B", font=F(12))
y = 70
for title, rs, split, nrows in blocks:
    d.text((PAD, y + 8), title, fill="#1f2e38", font=F(14, True)); y += 44
    for i, r in enumerate(rs):
        cx, cy = PAD + (i % COLS) * (T + PAD), y + (i // COLS) * (T + 34 + PAD)
        t = tile(split, r, T)
        if t: sheet.paste(t, (cx, cy))
        d.text((cx, cy + T + 3), f"#{i+1}  mayo share {r['mayo_share']:.2f}", fill="#1f2e38", font=F(11, True))
        d.text((cx, cy + T + 17), f"sharpness {r['sharpness']:.0f} | {r['file'][-26:-18] if 'WIN' in r['file'] else r['file'][:8]}", fill="#56636B", font=F(9))
    y += nrows * (T + 34 + PAD)
out = f"{OUT}/aburi_visual_check.png"; sheet.save(out, dpi=(200, 200)); print(out, sheet.size, [len(b[1]) for b in blocks])
