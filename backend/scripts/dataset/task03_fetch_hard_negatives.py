#!/usr/bin/env python3
"""Fetch real CC-licensed hard-negative images (nori without rice, empty plates) from Wikimedia Commons."""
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
HARD_NEG = BASE / "hard_negatives"
MANIFESTS = BASE / "manifests"


def main():
    HARD_NEG.mkdir(parents=True, exist_ok=True)
    MANIFESTS.mkdir(parents=True, exist_ok=True)

    # Search Wikimedia Commons for nori sheets (no rice) and empty ceramic plates
    queries = ["File:Nori", "yaki nori seaweed", "empty ceramic plate sushi"]
    rows = []
    seen_hashes = set()

    for q in queries:
        url = (
            "https://commons.wikimedia.org/w/api.php?action=query&generator=search"
            f"&gsrsearch={urllib.parse.quote(q)}&gsrnamespace=6&gsrlimit=15"
            "&prop=imageinfo&iiprop=url|extmetadata|size&format=json"
        )
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=15) as r:
                data = json.loads(r.read().decode())
            pages = data.get("query", {}).get("pages", {})
            for pid, p in pages.items():
                ii = (p.get("imageinfo") or [{}])[0]
                img_url = ii.get("url", "")
                lic = ii.get("extmetadata", {}).get("LicenseShortName", {}).get("value", "unknown")
                if not img_url.lower().endswith((".jpg", ".jpeg", ".png")):
                    continue
                if not any(k in lic.lower() for k in ["cc0", "cc-by", "cc by", "public domain", "gfdl"]):
                    continue
                try:
                    req2 = urllib.request.Request(img_url, headers=HEADERS)
                    with urllib.request.urlopen(req2, timeout=12) as resp2:
                        b = resp2.read()
                    h = hashlib.sha256(b).hexdigest()
                    if h in seen_hashes:
                        continue
                    im = cv2.imdecode(np.frombuffer(b, np.uint8), cv2.IMREAD_COLOR)
                    if im is None or min(im.shape[:2]) < 200:
                        continue
                    seen_hashes.add(h)
                    fname = f"hardneg_{len(rows)+1:03d}.jpg"
                    cv2.imwrite(str(HARD_NEG / fname), im, [cv2.IMWRITE_JPEG_QUALITY, 95])
                    rows.append({
                        "filename": fname,
                        "query": q,
                        "title": p.get("title", ""),
                        "license": lic,
                        "url": img_url,
                        "sha256": h,
                        "width": im.shape[1],
                        "height": im.shape[0],
                        "provenance": "REAL_HARD_NEGATIVE",
                    })
                except Exception:
                    continue
                if len(rows) >= 12:
                    break
        except Exception as e:
            print("Query err:", q, e)

    if rows:
        with open(MANIFESTS / "hard_negatives_manifest.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
    print(f"Downloaded {len(rows)} real hard-negative images.")


if __name__ == "__main__":
    main()

