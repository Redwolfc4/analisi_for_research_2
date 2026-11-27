#!/usr/bin/env python3
"""E11 Tasks 01 & 02: Read-Only Preflight, E10 Baseline Freeze, and 6-Case False Positive Investigation."""
import csv
import hashlib
import json
import platform
import shutil
import subprocess
from pathlib import Path
import cv2
import numpy as np
import torch
import ultralytics
from ultralytics import YOLO

from backend.machine_learning.yolo_service import YoloInferenceService

ROOT = Path(".")
E11_EXP = ROOT / "backend/datasets/gunkan_nori_hard_negative"
E11_DOCS = ROOT / "docs/07_final_scientific_closure/phase_01_1_e11_hard_negative_remediation"

for sub in ["real", "synthetic", "rejected", "manifests"]:
    (E11_EXP / sub).mkdir(parents=True, exist_ok=True)
for sub in ["manifests", "tables", "figures", "execution_logs", "e9d_e10_prediction_comparison"]:
    (E11_DOCS / sub).mkdir(parents=True, exist_ok=True)


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    git_sha = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    e10_pt = ROOT / "backend/runs/sushi/E10_gunkan_nori_expansion/weights/best.pt"
    e9d_pt = ROOT / "backend/runs/sushi/E9_D_synthetic_expansion/weights/best.pt"
    v8_dir = ROOT / "backend/data/sushi_v8_gunkan_nori_expanded"

    v8_counts = {
        s: len(list((v8_dir / s / "images").glob("*.*")))
        for s in ["train", "valid", "test_internal"]
    }

    env_snap = {
        "os": platform.platform(),
        "python": platform.python_version(),
        "torch": torch.__version__,
        "cuda_available": torch.cuda.is_available(),
        "cuda_device": torch.cuda.get_device_name(0) if torch.cuda.is_available() else "cpu",
        "ultralytics": ultralytics.__version__,
        "git_sha": git_sha,
    }
    (E11_DOCS / "manifests/environment_snapshot.json").write_text(json.dumps(env_snap, indent=2), encoding="utf-8")

    res_avail = {
        "disk_free_gb": round(shutil.disk_usage(".").free / (1024**3), 2),
        "local_sd_dreamshaper8_cached": (Path.home() / ".cache/huggingface/hub/models--Lykon--dreamshaper-8").exists(),
        "cuda_vram_total_mb": round(torch.cuda.get_device_properties(0).total_memory / (1024**2), 1) if torch.cuda.is_available() else 0,
    }
    (E11_DOCS / "manifests/resource_availability.json").write_text(json.dumps(res_avail, indent=2), encoding="utf-8")

    baseline_man = {
        "active_model_id": "E10_gunkan_nori_expansion",
        "e10_checkpoint": str(e10_pt),
        "e10_sha256": sha256_file(e10_pt),
        "e9d_checkpoint": str(e9d_pt),
        "e9d_sha256": sha256_file(e9d_pt),
        "v8_dataset_counts": v8_counts,
        "historical_hard_negatives_count": len(list((ROOT / "backend/datasets/gunkan_nori_expansion/hard_negatives").glob("*.jpg"))),
    }
    (E11_DOCS / "manifests/e10_baseline_manifest.json").write_text(json.dumps(baseline_man, indent=2), encoding="utf-8")

    # Task 02: Investigate 15 historical hard-negative images
    src_csv = ROOT / "backend/datasets/gunkan_nori_expansion/manifests/real_image_sources.csv"
    meta_by_fn = {r["filename"]: r for r in csv.DictReader(open(src_csv, encoding="utf-8"))}

    m_e9d = YOLO(str(e9d_pt))
    m_e10 = YOLO(str(e10_pt))
    hn_dir = ROOT / "backend/datasets/gunkan_nori_expansion/hard_negatives"

    hist_rows = []
    fp_rows = []
    fp_tiles = []

    for hp in sorted(hn_dir.glob("*.jpg")):
        meta = meta_by_fn.get(hp.name, {})
        im = cv2.imread(str(hp))
        H, W = im.shape[:2]

        r9 = m_e9d.predict(str(hp), conf=0.25, iou=0.55, verbose=False)[0]
        r10 = m_e10.predict(str(hp), conf=0.25, iou=0.55, verbose=False)[0]

        cls13_e9d = [b for b in r9.boxes if int(b.cls) == 13]
        cls13_e10 = [b for b in r10.boxes if int(b.cls) == 13]
        all_e10 = [(m_e10.names[int(b.cls)], round(float(b.conf), 3)) for b in r10.boxes]

        hist_rows.append({
            "filename": hp.name,
            "title": meta.get("title", ""),
            "license": meta.get("license", ""),
            "width": W,
            "height": H,
            "sha256": sha256_file(hp),
            "e9d_cls13_count": len(cls13_e9d),
            "e10_cls13_count": len(cls13_e10),
            "e10_all_preds": json.dumps(all_e10),
        })

        if cls13_e10:
            vis = im.copy()
            for b in cls13_e10:
                x1, y1, x2, y2 = [round(float(v), 1) for v in b.xyxy[0]]
                conf = round(float(b.conf), 4)
                bw_pct = round((x2 - x1) / W * 100, 1)
                bh_pct = round((y2 - y1) / H * 100, 1)
                fp_rows.append({
                    "filename": hp.name,
                    "actual_sushi_title": meta.get("title", ""),
                    "ground_truth_policy": "Out-of-taxonomy hard negative (not empty gunkan_nori)",
                    "predicted_class": "gunkan_nori (13)",
                    "confidence": conf,
                    "bbox_xyxy": f"[{x1}, {y1}, {x2}, {y2}]",
                    "object_size_pct": f"{bw_pct}% x {bh_pct}%",
                    "resolution": f"{W}x{H}",
                })
                cv2.rectangle(vis, (int(x1), int(y1)), (int(x2), int(y2)), (0, 0, 255), 4)
                cv2.putText(vis, f"FP gunkan_nori {conf*100:.1f}%", (int(x1), max(25, int(y1)-8)), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
            t = cv2.resize(vis, (320, 240))
            cv2.putText(t, f"{hp.name}: {meta.get('title','')[:22]}", (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (0, 255, 255), 1)
            fp_tiles.append(t)

    def write_csv(p: Path, rows: list):
        if not rows:
            return
        with open(p, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)

    write_csv(E11_DOCS / "tables/historical_hard_negative_manifest.csv", hist_rows)
    write_csv(E11_DOCS / "tables/false_positive_analysis.csv", fp_rows)

    if fp_tiles:
        while len(fp_tiles) % 3 != 0:
            fp_tiles.append(np.zeros((240, 320, 3), dtype=np.uint8))
        grid = np.vstack([np.hstack(fp_tiles[i:i+3]) for i in range(0, len(fp_tiles), 3)])
        cv2.imwrite(str(E11_DOCS / "figures/false_positive_contact_sheet.png"), grid)

    print("PREFLIGHT_OK:", json.dumps(baseline_man, indent=2))
    print(f"FP_CASES_LOGGED: {len(fp_rows)} false positive boxes across {len(fp_tiles)} images")


if __name__ == "__main__":
    main()

