"""Run E11-B inference on all 27 negative photos across all 21 classes at conf 0.25 and 0.30."""

import csv
import glob
import json
import os
from collections import Counter
from typing import Any
from ultralytics import YOLO

BACKEND_DIR = "/run/media/salahudin/New Volume/github/analisi_for_research_2/backend"
DATA_DIR = os.path.join(BACKEND_DIR, "data", "sushi_v9_hard_negative_curated")
WEIGHTS = os.path.join(BACKEND_DIR, "runs", "sushi", "E11_B_hard_negative_200", "weights", "best.pt")
OUT_DIR = os.path.join(BACKEND_DIR, "reports", "e11b_negative_eval")

os.makedirs(OUT_DIR, exist_ok=True)

SETS = [
    ("dev", os.path.join(DATA_DIR, "hard_negative_dev")),
    ("historical", os.path.join(DATA_DIR, "test_hard_negative_historical")),
    ("fresh", os.path.join(DATA_DIR, "test_hard_negative_fresh")),
]

model = YOLO(WEIGHTS)


def get_images(folder: str) -> list[str]:
    img_sub = os.path.join(folder, "images")
    target = img_sub if os.path.isdir(img_sub) else folder
    exts = ("*.jpg", "*.jpeg", "*.png", "*.webp", "*.JPG", "*.JPEG", "*.PNG")
    files = []
    for ext in exts:
        files.extend(glob.glob(os.path.join(target, ext)))
    return sorted(files)


def main() -> None:
    summary: dict[str, dict[str, Any]] = {}
    all_detections: list[list[Any]] = []

    for set_name, folder in SETS:
        imgs = get_images(folder)
        thresholds: dict[str, dict[str, Any]] = {}
        summary[set_name] = {
            "folder": folder,
            "n_images": len(imgs),
            "filenames": [os.path.basename(p) for p in imgs],
            "thresholds": thresholds,
        }
        for conf_th in (0.25, 0.30):
            imgs_with_fp = 0
            class_counts: Counter[str] = Counter()
            per_image: list[dict[str, Any]] = []
            preds = model.predict(
                source=imgs,
                imgsz=640,
                conf=conf_th,
                device=0,
                verbose=False,
            )
            for img_path, res in zip(imgs, preds):
                bname = os.path.basename(img_path)
                boxes = res.boxes
                dets: list[dict[str, Any]] = []
                if boxes is not None and len(boxes) > 0:
                    imgs_with_fp += 1
                    for cls_t, conf_t, xyxy in zip(boxes.cls, boxes.conf, boxes.xyxy):
                        cid = int(cls_t.item())
                        cname = str(res.names[cid])
                        cscore = round(float(conf_t.item()), 4)
                        class_counts[cname] += 1
                        dets.append({
                            "class_id_0based": cid,
                            "class_num_1based": cid + 1,
                            "class_name": cname,
                            "confidence": cscore,
                            "bbox": [round(float(x), 2) for x in xyxy.tolist()],
                        })
                        all_detections.append([
                            conf_th, set_name, bname, cid + 1, cname, cscore
                        ])
                per_image.append({"filename": bname, "n_detections": len(dets), "detections": dets})

            thresholds[str(conf_th)] = {
                "images_with_fp": imgs_with_fp,
                "total_detections": sum(class_counts.values()),
                "class_counts": dict(class_counts),
                "per_image": per_image,
            }

    with open(os.path.join(OUT_DIR, "negative_eval_all_classes.json"), "w") as f:
        json.dump(summary, f, indent=2)

    with open(os.path.join(OUT_DIR, "negative_detections.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["conf_thresh", "set", "filename", "class_num_1based", "class_name", "confidence"])
        w.writerows(all_detections)

    for set_name, info in summary.items():
        print(f"=== {set_name} (n={info['n_images']}) ===")
        for th, tinfo in info["thresholds"].items():
            print(f"  conf={th}: imgs_with_fp={tinfo['images_with_fp']}/{info['n_images']}, total_dets={tinfo['total_detections']}, classes={tinfo['class_counts']}")


if __name__ == "__main__":
    main()

