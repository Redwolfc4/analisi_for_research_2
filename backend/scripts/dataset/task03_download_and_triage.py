#!/usr/bin/env python3
"""Download Openverse & Wikimedia candidates, verify licenses/hashes, and render visual contact sheets."""
import csv
import hashlib
import json
import urllib.parse
import urllib.request
from pathlib import Path
import cv2
import numpy as np

HEADERS = {"User-Agent": "SushiResearchBot/1.0 (academic research; JOUTICA)"}
BASE = Path("backend/datasets/gunkan_nori_expansion")
STAGING = BASE / "staging_real"
MANIFESTS = BASE / "manifests"
DOCS_FIG = Path("docs/07_final_scientific_closure/phase_01_1_gunkan_nori_expansion/figures")

ALLOWED_LICENSES = {"cc0", "pdm", "by", "by-sa", "by-nc", "by-nc-sa", "by-nd", "by-nc-nd", "cc-by-sa-4.0", "cc-by-sa-3.0", "cc-by-sa-2.0", "cc-by-4.0", "cc-by-3.0", "cc-by-2.0", "cc-zero", "public domain", "cc0 1.0"}


def is_valid_license(lic: str) -> bool:
    l = (lic or "").strip().lower()
    if any(k in l for k in ["cc0", "cc-zero", "public domain", "pdm", "by", "gfdl"]):
        return True
    return l in ALLOWED_LICENSES


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def main():
    STAGING.mkdir(parents=True, exist_ok=True)
    DOCS_FIG.mkdir(parents=True, exist_ok=True)

    cand = json.loads((MANIFESTS / "api_search_candidates.json").read_text(encoding="utf-8"))
    items = cand.get("openverse", []) + cand.get("wikimedia", [])

    # Existing dataset hashes to prevent overlap
    existing_hashes = set()
    for p in Path("backend/data/sushi_v7_syn").rglob("*.jpg"):
        existing_hashes.add(hashlib.sha256(p.read_bytes()).hexdigest())

    rows = []
    seen_urls = set()
    seen_hashes = set()
    accepted_imgs = []

    for idx, it in enumerate(items):
        url = it.get("url")
        if not url or url in seen_urls:
            continue
        seen_urls.add(url)
        lic = str(it.get("license", "unknown"))
        if not is_valid_license(lic):
            continue

        ext = ".jpg"
        low = url.lower().split("?")[0]
        if low.endswith(".png"):
            ext = ".png"
        elif low.endswith(".webp"):
            ext = ".webp"
        elif not (low.endswith(".jpg") or low.endswith(".jpeg")):
            continue

        img_id = f"real_{len(rows)+1:04d}"
        out_path = STAGING / f"{img_id}{ext}"
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=12) as resp:
                data = resp.read()
            h = sha256_bytes(data)
            if h in existing_hashes or h in seen_hashes:
                continue
            arr = np.frombuffer(data, np.uint8)
            im = cv2.imdecode(arr, cv2.IMREAD_COLOR)
            if im is None:
                continue
            H, W = im.shape[:2]
            if min(H, W) < 200:
                continue
            seen_hashes.add(h)
            out_path.write_bytes(data)
            rows.append({
                "image_id": img_id,
                "filename": out_path.name,
                "source": it.get("source"),
                "title": (it.get("title") or "")[:120],
                "license": lic,
                "original_url": url,
                "source_page_url": it.get("foreign_landing_url") or it.get("descriptionurl") or "",
                "width": W,
                "height": H,
                "sha256": h,
                "provenance_type": "REAL_PUBLIC_LICENSED",
            })
            accepted_imgs.append((img_id, im))
        except Exception:
            continue
        if len(rows) >= 80:
            break

    with open(MANIFESTS / "real_download_staging.csv", "w", newline="", encoding="utf-8") as f:
        if rows:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)

    # Render contact sheets (20 per sheet)
    for s_idx in range(0, len(accepted_imgs), 20):
        chunk = accepted_imgs[s_idx:s_idx+20]
        tiles = []
        for img_id, im in chunk:
            t = cv2.resize(im, (200, 150))
            cv2.putText(t, img_id, (5, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 0), 2)
            tiles.append(t)
        while len(tiles) % 5 != 0:
            tiles.append(np.zeros((150, 200, 3), dtype=np.uint8))
        grid = np.vstack([np.hstack(tiles[i:i+5]) for i in range(0, len(tiles), 5)])
        sheet_p = DOCS_FIG / f"real_candidates_sheet_{s_idx//20 + 1:02d}.png"
        cv2.imwrite(str(sheet_p), grid)

    print(f"Downloaded & decoded {len(rows)} unique real licensed images.")


if __name__ == "__main__":
    main()

