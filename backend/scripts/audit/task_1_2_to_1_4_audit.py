#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Task 1.2, 1.3 & 1.4: Dataset Integrity, Data Leakage & Gunkan Nori RCA
======================================================================
Comprehensive read-only audit of backend/data/sushi_v6_curated/ across
train, valid, and test_internal splits.
"""

import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

import cv2
import numpy as np
import yaml
from PIL import Image, ImageDraw, ImageFont
from ultralytics import YOLO

PROJECT_ROOT = Path(__file__).resolve().parents[3]
BACKEND_DIR = PROJECT_ROOT / "backend"
DATASET_DIR = BACKEND_DIR / "data" / "sushi_v6_curated"
E8_WEIGHTS = BACKEND_DIR / "runs" / "sushi" / "E8_unified_21class_v7" / "weights" / "best.pt"
OUT_DIR = PROJECT_ROOT / "docs" / "07_final_scientific_closure" / "phase_01_model_dataset_lock"
MANIFESTS_DIR = OUT_DIR / "manifests"
TABLES_DIR = OUT_DIR / "tables"
FIGURES_DIR = OUT_DIR / "figures"


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def dhash64(img_bgr: np.ndarray, hash_size: int = 8) -> int:
    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
    resized = cv2.resize(gray, (hash_size + 1, hash_size), interpolation=cv2.INTER_AREA)
    diff = resized[:, 1:] > resized[:, :-1]
    val = 0
    for bit in diff.flatten():
        val = (val << 1) | int(bit)
    return val


def hamming(h1: int, h2: int) -> int:
    return (h1 ^ h2).bit_count()


def compute_iou(box1, box2) -> float:
    # xyxy
    x1 = max(box1[0], box2[0])
    y1 = max(box1[1], box2[1])
    x2 = min(box1[2], box2[2])
    y2 = min(box1[3], box2[3])
    inter = max(0.0, x2 - x1) * max(0.0, y2 - y1)
    area1 = max(0.0, box1[2] - box1[0]) * max(0.0, box1[3] - box1[1])
    area2 = max(0.0, box2[2] - box2[0]) * max(0.0, box2[3] - box2[1])
    union = area1 + area2 - inter
    return inter / union if union > 0 else 0.0


def extract_source_group(filename: str) -> tuple[str, int | None]:
    # Check Roboflow suffix .rf.<hash>
    base = filename.split(".rf.")[0]
    # Check private video frame pattern e.g. private__WIN_20260701_13_58_36_Pro_0344_jpg
    m_win = re.search(r"(WIN_\d{8}_\d{2}_\d{2}_\d{2}_Pro)_(\d+)", base)
    if m_win:
        return m_win.group(1), int(m_win.group(2))
    # Check general _frame_ or _0123 suffix
    m_num = re.search(r"(.+?)_(\d{3,5})(?:_jpg|_png)?$", base)
    if m_num:
        return m_num.group(1), int(m_num.group(2))
    return base, None


def main() -> None:
    MANIFESTS_DIR.mkdir(parents=True, exist_ok=True)
    TABLES_DIR.mkdir(parents=True, exist_ok=True)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    data_cfg = yaml.safe_load((DATASET_DIR / "data.yaml").read_text(encoding="utf-8"))
    class_names = {int(k): str(v) for k, v in data_cfg["names"].items()}
    num_classes = len(class_names)

    splits = ["train", "valid", "test_internal"]
    manifest_rows = []
    invalid_rows = []
    class_img_counts = {s: Counter() for s in splits}
    class_obj_counts = {s: Counter() for s in splits}
    split_records = {}  # key: (split, filename)

    gunkan_nori_instances = []

    print("Scanning dataset splits...")
    for split in splits:
        img_dir = DATASET_DIR / split / "images"
        lbl_dir = DATASET_DIR / split / "labels"
        imgs = sorted(img_dir.glob("*"))
        lbls = sorted(lbl_dir.glob("*.txt"))
        img_stems = {p.stem: p for p in imgs}
        lbl_stems = {p.stem: p for p in lbls}

        # Check orphan labels
        for stem, lp in lbl_stems.items():
            if stem not in img_stems:
                invalid_rows.append({"split": split, "file": lp.name, "issue": "ORPHAN_LABEL", "detail": "No matching image"})

        for img_path in imgs:
            lbl_path = lbl_stems.get(img_path.stem)
            if lbl_path is None:
                invalid_rows.append({"split": split, "file": img_path.name, "issue": "MISSING_LABEL", "detail": "No matching .txt"})
                continue

            img_bgr = cv2.imread(str(img_path))
            if img_bgr is None:
                invalid_rows.append({"split": split, "file": img_path.name, "issue": "CORRUPTED_IMAGE", "detail": "cv2.imread returned None"})
                continue

            h_img, w_img = img_bgr.shape[:2]
            f_sha = file_sha256(img_path)
            px_sha = hashlib.sha256(img_bgr.tobytes()).hexdigest()
            dh = dhash64(img_bgr)
            src_group, frame_num = extract_source_group(img_path.name)

            lines = [ln.strip() for ln in lbl_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
            if not lines:
                invalid_rows.append({"split": split, "file": lbl_path.name, "issue": "EMPTY_ANNOTATION", "detail": "0 objects"})

            seen_boxes = set()
            img_classes_present = set()
            parsed_boxes = []
            for idx, ln in enumerate(lines):
                parts = ln.split()
                if len(parts) != 5:
                    invalid_rows.append({"split": split, "file": lbl_path.name, "issue": "INVALID_FORMAT", "detail": f"line {idx+1}: {ln}"})
                    continue
                try:
                    cid = int(parts[0])
                    xc, yc, bw, bh = map(float, parts[1:])
                except ValueError:
                    invalid_rows.append({"split": split, "file": lbl_path.name, "issue": "PARSE_ERROR", "detail": f"line {idx+1}: {ln}"})
                    continue

                if cid < 0 or cid >= num_classes:
                    invalid_rows.append({"split": split, "file": lbl_path.name, "issue": "INVALID_CLASS_ID", "detail": f"cid={cid}"})
                    continue
                if bw <= 0 or bh <= 0:
                    invalid_rows.append({"split": split, "file": lbl_path.name, "issue": "ZERO_AREA_BOX", "detail": f"cid={cid}, w={bw}, h={bh}"})
                    continue
                if not (0.0 <= xc <= 1.0 and 0.0 <= yc <= 1.0 and 0.0 < bw <= 1.0 and 0.0 < bh <= 1.0):
                    invalid_rows.append({"split": split, "file": lbl_path.name, "issue": "OUT_OF_BOUND_BOX", "detail": f"cid={cid}, {xc},{yc},{bw},{bh}"})

                box_key = (cid, round(xc, 4), round(yc, 4), round(bw, 4), round(bh, 4))
                if box_key in seen_boxes:
                    invalid_rows.append({"split": split, "file": lbl_path.name, "issue": "DUPLICATE_BOX", "detail": f"cid={cid}"})
                seen_boxes.add(box_key)

                class_obj_counts[split][cid] += 1
                img_classes_present.add(cid)
                parsed_boxes.append((cid, xc, yc, bw, bh))

                if cid == 13:  # gunkan_nori
                    gunkan_nori_instances.append({
                        "split": split,
                        "image_path": str(img_path),
                        "filename": img_path.name,
                        "w_img": w_img,
                        "h_img": h_img,
                        "xc": xc,
                        "yc": yc,
                        "bw": bw,
                        "bh": bh,
                        "area_ratio": round(bw * bh, 5),
                        "all_boxes": parsed_boxes,
                    })

            for cid in img_classes_present:
                class_img_counts[split][cid] += 1

            rec = {
                "split": split,
                "filename": img_path.name,
                "stem": img_path.stem,
                "width": w_img,
                "height": h_img,
                "num_objects": len(parsed_boxes),
                "file_sha256": f_sha,
                "pixel_sha256": px_sha,
                "dhash64": f"{dh:016x}",
                "dhash_int": dh,
                "source_group": src_group,
                "frame_num": frame_num,
                "path": str(img_path),
            }
            manifest_rows.append({k: v for k, v in rec.items() if k not in ("dhash_int", "path")})
            split_records[(split, img_path.name)] = rec

    # Write dataset_manifest.csv & invalid_annotations.csv
    with open(TABLES_DIR / "dataset_manifest.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(manifest_rows[0].keys()))
        w.writeheader()
        w.writerows(manifest_rows)

    with open(TABLES_DIR / "invalid_annotations.csv", "w", newline="", encoding="utf-8") as f:
        fields = ["split", "file", "issue", "detail"]
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(invalid_rows)

    # Class distribution CSV
    dist_rows = []
    for cid in range(num_classes):
        row = {
            "class_id": cid,
            "class_name": class_names[cid],
            "train_images": class_img_counts["train"][cid],
            "train_objects": class_obj_counts["train"][cid],
            "valid_images": class_img_counts["valid"][cid],
            "valid_objects": class_obj_counts["valid"][cid],
            "test_images": class_img_counts["test_internal"][cid],
            "test_objects": class_obj_counts["test_internal"][cid],
            "total_objects": sum(class_obj_counts[s][cid] for s in splits),
        }
        dist_rows.append(row)
    with open(TABLES_DIR / "class_distribution.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(dist_rows[0].keys()))
        w.writeheader()
        w.writerows(dist_rows)

    # Class imbalance report
    train_objs = [class_obj_counts["train"][c] for c in range(num_classes)]
    max_obj = max(train_objs)
    min_obj = min(train_objs)
    imbalance_report = {
        "max_train_class": class_names[train_objs.index(max_obj)],
        "max_train_objects": max_obj,
        "min_train_class": class_names[train_objs.index(min_obj)],
        "min_train_objects": min_obj,
        "imbalance_ratio": round(max_obj / max(1, min_obj), 2),
        "minority_classes_under_150_train_objs": [
            {"class_id": c, "class_name": class_names[c], "train_objects": class_obj_counts["train"][c], "test_objects": class_obj_counts["test_internal"][c]}
            for c in range(num_classes) if class_obj_counts["train"][c] < 150
        ],
    }
    (MANIFESTS_DIR / "class_imbalance_report.json").write_text(json.dumps(imbalance_report, indent=2), encoding="utf-8")

    # Dataset lineage from manifest_sushi_v6.json if present
    v6_manifest_path = DATASET_DIR / "manifest_sushi_v6.json"
    lineage = json.loads(v6_manifest_path.read_text(encoding="utf-8")) if v6_manifest_path.exists() else {}
    (MANIFESTS_DIR / "dataset_lineage.json").write_text(json.dumps(lineage, indent=2), encoding="utf-8")

    # TASK 1.3: Data Leakage Audit
    print("Running Data Leakage Audit (Exact, Pixel, dHash, Temporal)...")
    by_fsha = defaultdict(list)
    by_pxsha = defaultdict(list)
    recs_by_split = {s: [] for s in splits}
    for rec in split_records.values():
        by_fsha[rec["file_sha256"]].append(rec)
        by_pxsha[rec["pixel_sha256"]].append(rec)
        recs_by_split[rec["split"]].append(rec)

    exact_dups = []
    for sha_type, mapping in [("FILE_SHA256", by_fsha), ("PIXEL_SHA256", by_pxsha)]:
        for sha_val, items in mapping.items():
            split_set = {it["split"] for it in items}
            if len(split_set) > 1:
                for i in range(len(items)):
                    for j in range(i + 1, len(items)):
                        if items[i]["split"] != items[j]["split"]:
                            exact_dups.append({
                                "match_type": sha_type,
                                "hash": sha_val[:16],
                                "split_a": items[i]["split"],
                                "file_a": items[i]["filename"],
                                "split_b": items[j]["split"],
                                "file_b": items[j]["filename"],
                            })

    with open(TABLES_DIR / "exact_duplicate_pairs.csv", "w", newline="", encoding="utf-8") as f:
        fields = ["match_type", "hash", "split_a", "file_a", "split_b", "file_b"]
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(exact_dups)

    # Near-duplicates cross-split (dHash <= 4)
    near_dups = []
    pairs_to_check = [("train", "valid"), ("train", "test_internal"), ("valid", "test_internal")]
    for s1, s2 in pairs_to_check:
        for r1 in recs_by_split[s1]:
            for r2 in recs_by_split[s2]:
                if r1["file_sha256"] == r2["file_sha256"]:
                    continue
                dist = hamming(r1["dhash_int"], r2["dhash_int"])
                if dist <= 4:
                    near_dups.append({
                        "split_a": s1,
                        "file_a": r1["filename"],
                        "split_b": s2,
                        "file_b": r2["filename"],
                        "dhash_hamming": dist,
                        "same_source_group": r1["source_group"] == r2["source_group"],
                    })

    with open(TABLES_DIR / "near_duplicate_candidates.csv", "w", newline="", encoding="utf-8") as f:
        fields = ["split_a", "file_a", "split_b", "file_b", "dhash_hamming", "same_source_group"]
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(near_dups)

    # Group & Temporal overlap
    groups_by_split = defaultdict(lambda: defaultdict(list))
    for rec in split_records.values():
        groups_by_split[rec["source_group"]][rec["split"]].append(rec)

    temporal_rows = []
    cross_split_groups = 0
    win_cross_split = 0
    for grp, sp_map in groups_by_split.items():
        if len(sp_map) > 1:
            cross_split_groups += 1
            if "WIN_" in grp:
                win_cross_split += 1
            # Compute min frame distance across splits if frame numbers exist
            sp_list = list(sp_map.keys())
            min_fdist = None
            for i in range(len(sp_list)):
                for j in range(i + 1, len(sp_list)):
                    f1s = [r["frame_num"] for r in sp_map[sp_list[i]] if r["frame_num"] is not None]
                    f2s = [r["frame_num"] for r in sp_map[sp_list[j]] if r["frame_num"] is not None]
                    if f1s and f2s:
                        d = min(abs(a - b) for a in f1s for b in f2s)
                        min_fdist = d if min_fdist is None else min(min_fdist, d)
            temporal_rows.append({
                "source_group": grp,
                "splits_present": ",".join(sorted(sp_map.keys())),
                "train_count": len(sp_map.get("train", [])),
                "valid_count": len(sp_map.get("valid", [])),
                "test_count": len(sp_map.get("test_internal", [])),
                "min_frame_distance": min_fdist if min_fdist is not None else "",
            })

    with open(TABLES_DIR / "temporal_overlap_report.csv", "w", newline="", encoding="utf-8") as f:
        fields = ["source_group", "splits_present", "train_count", "valid_count", "test_count", "min_frame_distance"]
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(temporal_rows)

    group_summary = {
        "total_unique_source_groups": len(groups_by_split),
        "cross_split_source_groups": cross_split_groups,
        "cross_split_win_video_sessions": win_cross_split,
        "exact_duplicate_cross_split_pairs": len(exact_dups),
        "near_duplicate_cross_split_pairs_dhash_le4": len(near_dups),
        "buffer_violations": {
            "le_10_frames": sum(1 for r in temporal_rows if r["min_frame_distance"] != "" and int(r["min_frame_distance"]) <= 10),
            "le_20_frames": sum(1 for r in temporal_rows if r["min_frame_distance"] != "" and int(r["min_frame_distance"]) <= 20),
            "le_30_frames": sum(1 for r in temporal_rows if r["min_frame_distance"] != "" and int(r["min_frame_distance"]) <= 30),
            "le_60_frames": sum(1 for r in temporal_rows if r["min_frame_distance"] != "" and int(r["min_frame_distance"]) <= 60),
        },
    }
    (MANIFESTS_DIR / "group_overlap_summary.json").write_text(json.dumps(group_summary, indent=2), encoding="utf-8")

    # TASK 1.4: Gunkan Nori Root Cause Analysis
    print(f"Running Gunkan Nori RCA on {len(gunkan_nori_instances)} instances...")
    yolo = YOLO(str(E8_WEIGHTS))
    inventory_rows = []
    confusion_counts = Counter()
    overlap_with_gunkan = 0
    contact_crops = []

    # Group by unique image path to avoid running YOLO twice on same image
    unique_gn_imgs = sorted({inst["image_path"] for inst in gunkan_nori_instances})
    preds_cache = {}
    for img_p in unique_gn_imgs:
        res = yolo.predict(source=img_p, conf=0.05, iou=0.55, verbose=False)[0]
        boxes_xyxy = res.boxes.xyxy.cpu().numpy() if res.boxes is not None else np.zeros((0, 4))
        confs = res.boxes.conf.cpu().numpy() if res.boxes is not None else np.zeros((0,))
        clss = res.boxes.cls.cpu().numpy().astype(int) if res.boxes is not None else np.zeros((0,), dtype=int)
        preds_cache[img_p] = (boxes_xyxy, confs, clss)

    for inst in gunkan_nori_instances:
        w_img, h_img = inst["w_img"], inst["h_img"]
        gt_xyxy = [
            (inst["xc"] - inst["bw"] / 2) * w_img,
            (inst["yc"] - inst["bh"] / 2) * h_img,
            (inst["xc"] + inst["bw"] / 2) * w_img,
            (inst["yc"] + inst["bh"] / 2) * h_img,
        ]
        # Check overlap with other GT gunkan classes in same image
        other_gunkan_overlap = False
        for cid, xc, yc, bw, bh in inst["all_boxes"]:
            if cid in (1, 12, 20):  # capelin_roe_gunkan, corn_mayo_gunkan, tobiko_gunkan
                o_xyxy = [(xc - bw / 2) * w_img, (yc - bh / 2) * h_img, (xc + bw / 2) * w_img, (yc + bh / 2) * h_img]
                if compute_iou(gt_xyxy, o_xyxy) > 0.15:
                    other_gunkan_overlap = True
        if other_gunkan_overlap:
            overlap_with_gunkan += 1

        boxes_xyxy, confs, clss = preds_cache[inst["image_path"]]
        best_iou = 0.0
        best_cls = "NONE_DETECTED"
        best_conf = 0.0
        for p_box, p_conf, p_cls in zip(boxes_xyxy, confs, clss):
            iou = compute_iou(gt_xyxy, p_box.tolist())
            if iou > best_iou:
                best_iou = iou
                best_cls = class_names[int(p_cls)]
                best_conf = float(p_conf)

        confusion_counts[best_cls] += 1
        inventory_rows.append({
            "split": inst["split"],
            "filename": inst["filename"],
            "area_ratio": inst["area_ratio"],
            "overlaps_other_gunkan_gt": other_gunkan_overlap,
            "best_pred_class_at_box": best_cls,
            "best_pred_conf": round(best_conf, 4),
            "best_pred_iou": round(best_iou, 4),
        })

        if len(contact_crops) < 16:
            contact_crops.append((inst, gt_xyxy, best_cls, best_conf, best_iou, boxes_xyxy, confs, clss))

    with open(TABLES_DIR / "gunkan_nori_instance_inventory.csv", "w", newline="", encoding="utf-8") as f:
        if inventory_rows:
            w = csv.DictWriter(f, fieldnames=list(inventory_rows[0].keys()))
            w.writeheader()
            w.writerows(inventory_rows)

    gn_analysis = {
        "total_gunkan_nori_instances": len(gunkan_nori_instances),
        "by_split": dict(Counter(r["split"] for r in gunkan_nori_instances)),
        "overlapping_other_gunkan_gt_count": overlap_with_gunkan,
        "predicted_class_confusion_at_gt_box": dict(confusion_counts),
    }
    (MANIFESTS_DIR / "gunkan_nori_confusion_analysis.json").write_text(json.dumps(gn_analysis, indent=2), encoding="utf-8")

    # Build Contact Sheet (4x4 grid)
    if contact_crops:
        cell_w, cell_h = 360, 280
        cols = 4
        rows_cnt = (len(contact_crops) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * cell_w, rows_cnt * cell_h), (15, 28, 43))
        draw = ImageDraw.Draw(sheet)
        for idx, (inst, gt_xyxy, b_cls, b_conf, b_iou, p_boxes, p_confs, p_clss) in enumerate(contact_crops):
            im = Image.open(inst["image_path"]).convert("RGB")
            ow, oh = im.size
            im_resized = im.resize((cell_w - 10, cell_h - 50))
            sx, sy = (cell_w - 10) / ow, (cell_h - 50) / oh
            d_im = ImageDraw.Draw(im_resized)
            # Draw GT green
            d_im.rectangle([gt_xyxy[0]*sx, gt_xyxy[1]*sy, gt_xyxy[2]*sx, gt_xyxy[3]*sy], outline=(34, 197, 94), width=3)
            # Draw top overlapping pred red
            for pb, pc, pcl in zip(p_boxes, p_confs, p_clss):
                if compute_iou(gt_xyxy, pb.tolist()) > 0.1:
                    d_im.rectangle([pb[0]*sx, pb[1]*sy, pb[2]*sx, pb[3]*sy], outline=(239, 68, 68), width=2)
            cx = (idx % cols) * cell_w + 5
            cy = (idx // cols) * cell_h + 5
            sheet.paste(im_resized, (cx, cy))
            caption = f"[{inst['split']}] GT: gunkan_nori\nPred: {b_cls[:18]} ({b_conf:.2f}) IoU:{b_iou:.2f}"
            draw.text((cx, cy + cell_h - 48), caption, fill=(248, 250, 252))
        sheet.save(FIGURES_DIR / "gunkan_nori_contact_sheet.png")

    print("=== AUDIT SUMMARY ===")
    print("Invalid annotation issues:", len(invalid_rows))
    print("Exact duplicate cross-split pairs:", len(exact_dups))
    print("Near-duplicate cross-split pairs (dHash<=4):", len(near_dups))
    print("Cross-split source groups:", cross_split_groups, "(WIN sessions:", win_cross_split, ")")
    print("Gunkan nori instances:", gn_analysis)


if __name__ == "__main__":
    main()

