#!/usr/bin/env python3
"""Query Openverse and Wikimedia Commons APIs for real gunkan_nori and hard-negative sushi images."""
import json
import urllib.parse
import urllib.request
from pathlib import Path

HEADERS = {"User-Agent": "SushiResearchBot/1.0 (academic research; JOUTICA)"}


def query_openverse():
    queries = [
        "gunkan sushi",
        "gunkanmaki",
        "gunkan nori",
        "nori sushi rice",
        "軍艦巻き",
        "軍艦巻",
        "シャリ 海苔",
    ]
    all_items = {}
    for q in queries:
        url = f"https://api.openverse.org/v1/images/?q={urllib.parse.quote(q)}&page_size=20"
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=15) as r:
                data = json.loads(r.read().decode())
                res = data.get("results", [])
                print(f"OPENVERSE [{q}]: total={data.get('result_count', 0)}, returned={len(res)}")
                for item in res:
                    uid = item.get("id")
                    if uid and uid not in all_items:
                        all_items[uid] = {
                            "source": "openverse",
                            "query": q,
                            "id": uid,
                            "title": item.get("title"),
                            "license": item.get("license"),
                            "license_version": item.get("license_version"),
                            "url": item.get("url"),
                            "foreign_landing_url": item.get("foreign_landing_url"),
                            "width": item.get("width"),
                            "height": item.get("height"),
                        }
        except Exception as e:
            print(f"OPENVERSE [{q}] error: {e}")
    return list(all_items.values())


def query_wikimedia():
    categories = ["Category:Gunkanmaki", "Category:Sushi_rice", "Category:Nori"]
    items = []
    for cat in categories:
        url = (
            "https://commons.wikimedia.org/w/api.php?action=query&generator=categorymembers"
            f"&gcmtitle={urllib.parse.quote(cat)}&gcmtype=file&gcmlimit=50"
            "&prop=imageinfo&iiprop=url|extmetadata|size&format=json"
        )
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=15) as r:
                data = json.loads(r.read().decode())
                pages = data.get("query", {}).get("pages", {})
                print(f"WIKIMEDIA [{cat}]: {len(pages)} files")
                for pid, p in pages.items():
                    ii = (p.get("imageinfo") or [{}])[0]
                    meta = ii.get("extmetadata", {})
                    lic = meta.get("LicenseShortName", {}).get("value", "unknown")
                    items.append({
                        "source": "wikimedia_commons",
                        "category": cat,
                        "title": p.get("title"),
                        "license": lic,
                        "url": ii.get("url"),
                        "descriptionurl": ii.get("descriptionurl"),
                        "width": ii.get("width"),
                        "height": ii.get("height"),
                    })
        except Exception as e:
            print(f"WIKIMEDIA [{cat}] error: {e}")
    return items


def main():
    out = Path("backend/datasets/gunkan_nori_expansion/manifests")
    out.mkdir(parents=True, exist_ok=True)
    ov = query_openverse()
    wm = query_wikimedia()
    (out / "api_search_candidates.json").write_text(
        json.dumps({"openverse": ov, "wikimedia": wm}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"Saved {len(ov)} Openverse + {len(wm)} Wikimedia candidates")


if __name__ == "__main__":
    main()

