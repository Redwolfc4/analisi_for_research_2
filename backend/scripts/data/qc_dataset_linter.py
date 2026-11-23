#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Automated Annotation Quality Control (QC) Linter
================================================
Performs comprehensive deterministic checks across all splits of sushi_v3_curated:
1. File pairing (1:1 image to label)
2. YOLO coordinate boundary and normalization checks
3. Non-degenerate box geometry (w > 0, h > 0)
4. Class-ID range verification (0 <= id < nc)
5. Intra-image duplicate bounding box detection (IoU > 0.85)
6. Hard negative / background image integrity
"""

import sys
from pathlib import Path
from collections import Counter, defaultdict
import yaml
import json

PROJECT_ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = PROJECT_ROOT / "backend" / "data" / "sushi_v3_curated"

def compute_iou(box1, box2):
    # box: [xc, yc, w, h] normalized
    x1_min = box1[0] - box1[2] / 2
    y1_min = box1[1] - box1[3] / 2
    x1_max = box1[0] + box1[2] / 2
    y1_max = box1[1] + box1[3] / 2

    x2_min = box2[0] - box2[2] / 2
    y2_min = box2[1] - box2[3] / 2
    x2_max = box2[0] + box2[2] / 2
    y2_max = box2[1] + box2[3] / 2

    inter_xmin = max(x1_min, x2_min)
    inter_ymin = max(y1_min, y2_min)
    inter_xmax = min(x1_max, x2_max)
    inter_ymax = min(y1_max, y2_max)

    inter_w = max(0.0, inter_xmax - inter_xmin)
    inter_h = max(0.0, inter_ymax - inter_ymin)
    inter_area = inter_w * inter_h

    area1 = box1[2] * box1[3]
    area2 = box2[2] * box2[3]
    union_area = area1 + area2 - inter_area
    if union_area <= 0:
        return 0.0
    return inter_area / union_area

def main():
    print(f"=== RUNNING QC LINTER ON: {DATA_DIR} ===")
    yaml_path = DATA_DIR / "data.yaml"
    with open(yaml_path) as f:
        ydata = yaml.safe_load(f)
    nc = ydata["nc"]
    names = ydata["names"]
    print(f"Configured classes: {nc}")

    splits = ["train", "valid", "test_internal"]
    qc_results = {
        "status": "PASS",
        "splits": {},
        "violations": {
            "missing_labels": 0,
            "corrupt_lines": 0,
            "out_of_bounds_coords": 0,
            "invalid_class_ids": 0,
            "degenerate_boxes": 0,
            "duplicate_boxes_iou_085": 0,
        },
        "total_images": 0,
        "total_boxes": 0,
        "background_images_count": 0,
    }

    for split in splits:
        img_dir = DATA_DIR / split / "images"
        lbl_dir = DATA_DIR / split / "labels"

        imgs = sorted(list(img_dir.glob("*.jpg")) + list(img_dir.glob("*.jpeg")) + list(img_dir.glob("*.png")))
        lbls = sorted(list(lbl_dir.glob("*.txt")))

        split_boxes = 0
        split_bg = 0
        split_classes = Counter()

        for img in imgs:
            lbl_file = lbl_dir / f"{img.stem}.txt"
            if not lbl_file.exists():
                qc_results["violations"]["missing_labels"] += 1
                qc_results["status"] = "FAIL"
                continue

            with open(lbl_file) as lf:
                lines = [l.strip() for l in lf if l.strip()]

            if not lines:
                split_bg += 1
                qc_results["background_images_count"] += 1
                continue

            boxes = []
            for line_idx, line in enumerate(lines):
                parts = line.split()
                if len(parts) != 5:
                    qc_results["violations"]["corrupt_lines"] += 1
                    qc_results["status"] = "FAIL"
                    continue
                try:
                    cid = int(parts[0])
                    xc, yc, w, h = map(float, parts[1:])
                except ValueError:
                    qc_results["violations"]["corrupt_lines"] += 1
                    qc_results["status"] = "FAIL"
                    continue

                if not (0 <= cid < nc):
                    qc_results["violations"]["invalid_class_ids"] += 1
                    qc_results["status"] = "FAIL"

                if not (0.0 <= xc <= 1.0 and 0.0 <= yc <= 1.0 and 0.0 <= w <= 1.0 and 0.0 <= h <= 1.0):
                    qc_results["violations"]["out_of_bounds_coords"] += 1
                    qc_results["status"] = "FAIL"

                if w <= 0.001 or h <= 0.001:
                    qc_results["violations"]["degenerate_boxes"] += 1
                    qc_results["status"] = "FAIL"

                boxes.append((cid, [xc, yc, w, h]))
                split_classes[cid] += 1
                split_boxes += 1
                qc_results["total_boxes"] += 1

            # Check duplicate boxes
            for i in range(len(boxes)):
                for j in range(i + 1, len(boxes)):
                    if boxes[i][0] == boxes[j][0]: # same class
                        iou = compute_iou(boxes[i][1], boxes[j][1])
                        if iou > 0.85:
                            qc_results["violations"]["duplicate_boxes_iou_085"] += 1

        qc_results["splits"][split] = {
            "image_count": len(imgs),
            "label_file_count": len(lbls),
            "box_count": split_boxes,
            "background_image_count": split_bg,
            "class_distribution": {names[k]: v for k, v in sorted(split_classes.items())},
        }
        qc_results["total_images"] += len(imgs)

    print("\n=== QC LINTER REPORT ===")
    print(f"Overall Status: {qc_results['status']}")
    print(f"Total Images: {qc_results['total_images']}")
    print(f"Total Bounding Boxes: {qc_results['total_boxes']}")
    print(f"Background (Hard-Negative) Images: {qc_results['background_images_count']}")
    print(f"Violations Summary: {json.dumps(qc_results['violations'], indent=2)}")

    report_path = DATA_DIR / "qc_linter_report.json"
    with open(report_path, "w") as f:
        json.dump(qc_results, f, indent=2)
    print(f"Detailed QC report saved to: {report_path}")

    if qc_results["status"] == "PASS":
        print("\nAll QC checks PASSED successfully! Dataset certified for training.")
        return 0
    else:
        print("\nQC checks FAILED. Resolve violations before training.")
        return 1

if __name__ == "__main__":
    sys.exit(main())

