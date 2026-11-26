#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Task 1.1.2: Human Approval & Annotation Verification Package
============================================================
Builds visual contact sheet and structured human review records for:
- All 14 test_internal gunkan_nori -> tobiko_gunkan candidate corrections
- All 5 train/valid gunkan_nori instances with E8 prediction mismatch
Note: Sets status to PENDING_HUMAN_REVIEW (never fabricates human sign-off).
"""

import csv
from pathlib import Path

from PIL import Image, ImageDraw

PROJECT_ROOT = Path(__file__).resolve().parents[3]
V6_DIR = PROJECT_ROOT / "backend" / "data" / "sushi_v6_curated"
INVENTORY_CSV = PROJECT_ROOT / "docs" / "07_final_scientific_closure" / "phase_01_model_dataset_lock" / "tables" / "gunkan_nori_instance_inventory.csv"
OUT_DIR = PROJECT_ROOT / "docs" / "07_final_scientific_closure" / "phase_01_1_scientific_gap_closure"
TABLES_DIR = OUT_DIR / "tables"
FIGURES_DIR = OUT_DIR / "figures"
REVIEW_PKG_DIR = OUT_DIR / "annotation_review_package"


def main() -> None:
    TABLES_DIR.mkdir(parents=True, exist_ok=True)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    REVIEW_PKG_DIR.mkdir(parents=True, exist_ok=True)

    rows = list(csv.DictReader(open(INVENTORY_CSV, encoding="utf-8")))
    test_14 = [r for r in rows if r["split"] == "test_internal"]
    train_valid_5 = [r for r in rows if r["split"] in ("train", "valid") and r["best_pred_class_at_box"] != "gunkan_nori"]

    all_review_items = test_14 + train_valid_5
    decision_rows = []
    before_after_rows = []

    cell_w, cell_h = 360, 270
    cols = 4
    rows_cnt = (len(all_review_items) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cell_w, rows_cnt * cell_h), (15, 28, 43))
    draw = ImageDraw.Draw(sheet)

    for idx, item in enumerate(all_review_items):
        sp = item["split"]
        fn = item["filename"]
        img_p = V6_DIR / sp / "images" / fn
        lbl_p = V6_DIR / sp / "labels" / f"{Path(fn).stem}.txt"

        im = Image.open(img_p).convert("RGB")
        im_r = im.resize((cell_w - 10, cell_h - 55))
        d_im = ImageDraw.Draw(im_r)

        gn_line = 0
        for l_idx, ln in enumerate(lbl_p.read_text(encoding="utf-8").splitlines(), start=1):
            parts = ln.strip().split()
            if parts and int(parts[0]) == 13:
                gn_line = l_idx
                xc, yc, bw, bh = map(float, parts[1:])
                d_im.rectangle(
                    [(xc - bw / 2) * (cell_w - 10), (yc - bh / 2) * (cell_h - 55),
                     (xc + bw / 2) * (cell_w - 10), (yc + bh / 2) * (cell_h - 55)],
                    outline=(34, 197, 94),
                    width=3,
                )

        cx = (idx % cols) * cell_w + 5
        cy = (idx // cols) * cell_h + 5
        sheet.paste(im_r, (cx, cy))

        is_test14 = (sp == "test_internal")
        proposed = "tobiko_gunkan" if is_test14 else item["best_pred_class_at_box"]
        caption = f"[{idx+1}] {sp} | GT: gunkan_nori\nProposed: {proposed} ({item['best_pred_conf']})"
        draw.text((cx, cy + cell_h - 48), caption, fill=(248, 250, 252))

        decision_rows.append({
            "image_id": fn,
            "split": sp,
            "annotation_line": gn_line,
            "original_class": "gunkan_nori",
            "proposed_class": proposed,
            "visual_evidence": "Orange fish-roe topping visible on nori cup" if is_test14 else f"E8 predicted {proposed} (conf={item['best_pred_conf']})",
            "reviewer_decision": "PENDING_HUMAN_SIGN_OFF",
            "reviewer_identifier": "UNASSIGNED",
            "review_date": "PENDING",
            "status": "PENDING_HUMAN_REVIEW",
        })
        before_after_rows.append({
            "image_id": fn,
            "split": sp,
            "before_class_id": 13,
            "before_class_name": "gunkan_nori",
            "v7_remediated_class_id": 20 if is_test14 else 13,
            "v7_remediated_class_name": "tobiko_gunkan" if is_test14 else "gunkan_nori",
            "human_verification_status": "PENDING_HUMAN_REVIEW",
        })

    sheet.save(FIGURES_DIR / "gunkan_nori_human_review_contact_sheet.png")
    sheet.save(REVIEW_PKG_DIR / "gunkan_nori_human_review_contact_sheet.png")

    with open(TABLES_DIR / "annotation_review_decisions.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(decision_rows[0].keys()))
        w.writeheader()
        w.writerows(decision_rows)
    with open(TABLES_DIR / "annotation_before_after_manifest.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(before_after_rows[0].keys()))
        w.writeheader()
        w.writerows(before_after_rows)

    print(f"Generated human review package: {len(test_14)} test_internal + {len(train_valid_5)} train/valid items = {len(all_review_items)} total.")


if __name__ == "__main__":
    main()

