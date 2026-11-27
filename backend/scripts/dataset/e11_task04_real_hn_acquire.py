#!/usr/bin/env python3
"""E11 Task 04: Acquire real CC/PD hard-negative gunkan images from Openverse & Wikimedia Commons."""
import csv
import hashlib
import json
import urllib.parse
import urllib.request
from pathlib import Path
import cv2
import numpy as np

HEADERS = {"User-Agent": "SushiResearchBot/1.0 (academic research; JOUTICA)"}
BASE = Path("backend/datasets/gunkan_nori_hard_negative")
REAL_DIR = BASE / "real"
REJ_DIR = BASE / "rejected"
MAN_DIR = BASE / "manifests"
DOCS_DIR = Path("docs/07_final_scientific_closure/phase_01_1_e11_hard_negative_remediation")
DOCS_FIG = DOCS_DIR / "figures"
DOCS_TBL = DOCS_DIR / "tables"

QUERIES = [
    ("uni_gunkan", ["uni gunkan", "sea urchin sushi", "ウニ 軍艦", "雲丹 寿司"]),
    ("ikura_gunkan", ["ikura gunkan", "ikura sushi", "salmon roe sushi", "イクラ 軍艦"]),
    ("shiroebi_gunkan", ["shiroebi sushi", "white shrimp sushi", "白えび 寿司"]),
    ("kobashira_gunkan", ["kobashira sushi", "scallop gunkan", "小柱 軍艦"]),
    ("squid_gunkan", ["ika gunkan", "squid sushi nori", "イカ 軍艦"]),
    ("spicy_shrimp_gunkan", ["ebimayo sushi", "shrimp mayo sushi", "エビマヨ 軍艦"]),
    ("mixed_gunkan", ["gunkan sushi platter", "gunkanmaki", "軍艦巻き"]),
]

ALLOWED_LICENSES = {"cc0", "pdm", "by", "by-sa", "by-nc", "by-nc-sa", "by-nd", "by-nc-nd", "cc-by", "cc-by-sa", "public domain", "gfdl"}


def valid_license(lic: str) -> bool:
    l = (lic or "").strip().lower()
    return any(k in l for k in ALLOWED_LICENSES)


def dhash64(img_bgr: np.ndarray) -> str:
    g = cv2.cvtColor(cv2.resize(img_bgr, (9, 8), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    diff = g[:, 1:] > g[:, :-1]
    return f"{int(''.join('1' if b else '0' for b in diff.flatten()), 2):016x}"


def main():
    for d in [REAL_DIR, REJ_DIR, MAN_DIR, DOCS_FIG, DOCS_TBL]:
        d.mkdir(parents=True, exist_ok=True)

    # Protected hashes: v8 + 15 historical hard negatives
    protected_sha = set()
    protected_dhash = set()
    for p in list(Path("backend/data/sushi_v8_gunkan_nori_expanded").rglob("*.*")) + list(
        Path("backend/datasets/gunkan_nori_expansion/hard_negatives").glob("*.jpg")
    ):
        if p.is_file() and p.suffix.lower() in {".jpg", ".jpeg", ".png"}:
            protected_sha.add(hashlib.sha256(p.read_bytes()).hexdigest())
            im = cv2.imread(str(p))
            if im is not None:
                protected_dhash.add(dhash64(im))

    candidates = []
    seen_urls = set()

    for cat, qlist in QUERIES:
        for q in qlist:
            for page in [1, 2]:
                url = f"https://api.openverse.org/v1/images/?q={urllib.parse.quote(q)}&page={page}&page_size=20"
                try:
                    req = urllib.request.Request(url, headers=HEADERS)
                    with urllib.request.urlopen(req, timeout=12) as r:
                        data = json.loads(r.read().decode())
                    for it in data.get("results", []):
                        u = it.get("url")
                        if not u or u in seen_urls:
                            continue
                        seen_urls.add(u)
                        candidates.append({
                            "category": cat,
                            "query": q,
                            "source": "openverse",
                            "title": (it.get("title") or "")[:120],
                            "license": str(it.get("license", "")),
                            "url": u,
                            "source_page_url": it.get("foreign_landing_url") or "",
                            "source_group": it.get("creator") or it.get("source") or "openverse",
                        })
                except Exception:
                    continue

    # Download & filter
    accepted_rows, rejected_rows = [], []
    seen_sha, seen_dhash = set(), set()
    tiles = []

    for c in candidates:
        u = c["url"]
        low = u.lower().split("?")[0]
        if not low.endswith((".jpg", ".jpeg", ".png")):
            continue
        if not valid_license(c["license"]):
            continue
        try:
            req = urllib.request.Request(u, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=10) as resp:
                raw = resp.read()
            sha = hashlib.sha256(raw).hexdigest()
            if sha in protected_sha or sha in seen_sha:
                rejected_rows.append({**c, "sha256": sha, "status": "REJECTED_DUPLICATE", "reason": "Protected or duplicate SHA-256"})
                continue
            im = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR)
            if im is None or min(im.shape[:2]) < 200:
                rejected_rows.append({**c, "sha256": sha, "status": "REJECTED_LOW_QUALITY", "reason": "Unreadable or <200px"})
                continue
            dh = dhash64(im)
            if dh in protected_dhash or dh in seen_dhash:
                rejected_rows.append({**c, "sha256": sha, "status": "REJECTED_DUPLICATE", "reason": "Perceptual dhash overlap"})
                continue
            seen_sha.add(sha)
            seen_dhash.add(dh)
            fname = f"real_hn_{len(accepted_rows)+1:04d}.jpg"
            cv2.imwrite(str(REAL_DIR / fname), im, [cv2.IMWRITE_JPEG_QUALITY, 95])
            H, W = im.shape[:2]
            accepted_rows.append({
                "filename": fname,
                "category": c["category"],
                "title": c["title"],
                "license": c["license"],
                "original_url": u,
                "source_page_url": c["source_page_url"],
                "source_group": c["source_group"],
                "width": W,
                "height": H,
                "sha256": sha,
                "dhash": dh,
                "provenance": "REAL_PUBLIC_LICENSED",
                "status": "ACCEPTED_REAL",
            })
            t = cv2.resize(im, (200, 150))
            cv2.putText(t, f"{fname[:12]} {c['category'][:8]}", (4, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 255, 0), 1)
            tiles.append((fname, t))
        except Exception:
            continue
        if len(accepted_rows) >= 120:
            break

    def write_csv(p: Path, rows: list):
        if not rows:
            p.write_text("", encoding="utf-8")
            return
        fields = list(dict.fromkeys(k for r in rows for k in r.keys()))
        with open(p, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
            w.writeheader()
            w.writerows(rows)

    for target in [MAN_DIR, DOCS_TBL]:
        write_csv(target / "real_image_sources.csv", accepted_rows)
        write_csv(target / "download_manifest.csv", accepted_rows + rejected_rows)
        write_csv(target / "rejected_images.csv", rejected_rows)

    for s in range(0, len(tiles), 20):
        chunk = [t for _, t in tiles[s:s+20]]
        while len(chunk) % 5 != 0:
            chunk.append(np.zeros((150, 200, 3), dtype=np.uint8))
        grid = np.vstack([np.hstack(chunk[i:i+5]) for i in range(0, len(chunk), 5)])
        cv2.imwrite(str(DOCS_FIG / f"real_hn_candidates_{s//20 + 1:02d}.png"), grid)

    print(f"OPENVERSE_CANDIDATES: {len(candidates)} | REAL_DOWNLOADED_ACCEPTED: {len(accepted_rows)} | REJECTED: {len(rejected_rows)}")


if __name__ == "__main__":
    main()

