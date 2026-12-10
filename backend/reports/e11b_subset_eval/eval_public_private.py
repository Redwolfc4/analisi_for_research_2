"""Evaluate E11-B on full, public, and private subsets of valid and test_internal."""

import csv
import glob
import json
import os
from collections import Counter, defaultdict
from ultralytics import YOLO

BACKEND_DIR = "/run/media/salahudin/New Volume/github/analisi_for_research_2/backend"
DATA_DIR = os.path.join(BACKEND_DIR, "data", "sushi_v9_hard_negative_curated")
WEIGHTS = os.path.join(BACKEND_DIR, "runs", "sushi", "E11_B_hard_negative_200", "weights", "best.pt")
OUT_DIR = os.path.join(BACKEND_DIR, "reports", "e11b_subset_eval")
SCRATCH_DIR = "/tmp/e11b_subset_eval"

os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(SCRATCH_DIR, exist_ok=True)

with open(os.path.join(DATA_DIR, "data.yaml"), "r") as f:
    yaml_text = f.read()
names_block = yaml_text.split("names:")[1]


def parse_names(block: str) -> dict[int, str]:
    mapping = {}
    for line in block.strip().splitlines():
        line = line.strip()
        if ":" in line:
            k, v = line.split(":", 1)
            mapping[int(k.strip())] = v.strip()
    return mapping


CLASS_NAMES = parse_names(names_block)
model = YOLO(WEIGHTS)


def count_instances(label_files: list[str]) -> dict[int, int]:
    counts: Counter[int] = Counter()
    for lp in label_files:
        if not os.path.exists(lp):
            continue
        with open(lp, "r") as f:
            for line in f:
                parts = line.strip().split()
                if parts:
                    counts[int(parts[0])] += 1
    return dict(counts)


def make_subset_yaml(split_name: str, subset_tag: str, img_files: list[str]) -> tuple[str, int, dict[int, int]]:
    root = os.path.join(SCRATCH_DIR, f"ds_{subset_tag}")
    img_dir = os.path.join(root, "eval", "images")
    lbl_dir = os.path.join(root, "eval", "labels")
    os.makedirs(img_dir, exist_ok=True)
    os.makedirs(lbl_dir, exist_ok=True)

    # Clear existing symlinks if any
    for d in (img_dir, lbl_dir):
        for old in os.listdir(d):
            os.unlink(os.path.join(d, old))

    label_files = []
    sources = set()
    for src_img in img_files:
        base = os.path.basename(src_img)
        stem = os.path.splitext(base)[0]
        sources.add(base.split(".rf.")[0])
        src_lbl = os.path.join(DATA_DIR, split_name, "labels", f"{stem}.txt")
        label_files.append(src_lbl)
        os.symlink(src_img, os.path.join(img_dir, base))
        if os.path.exists(src_lbl):
            os.symlink(src_lbl, os.path.join(lbl_dir, f"{stem}.txt"))

    yaml_path = os.path.join(root, "data.yaml")
    with open(yaml_path, "w") as f:
        f.write(
            f"path: {root}\n"
            "train: eval/images\n"
            "val: eval/images\n"
            "test: eval/images\n"
            "nc: 21\n"
            f"names:{names_block}"
        )
    return yaml_path, len(sources), count_instances(label_files)


def run_eval(split_name: str, subset_tag: str, img_files: list[str]) -> dict:
    yaml_path, n_sources, inst_counts = make_subset_yaml(split_name, subset_tag, img_files)
    r = model.val(
        data=yaml_path,
        split="test",
        imgsz=640,
        batch=16,
        workers=0,
        device=0,
        verbose=False,
        plots=False,
        project=os.path.join(SCRATCH_DIR, "runs"),
        name=subset_tag,
        exist_ok=True,
    )
    p = float(r.box.mp)
    rc = float(r.box.mr)
    f1 = 2 * p * rc / (p + rc) if (p + rc) > 0 else 0.0

    per_class = {}
    for idx, cls_id in enumerate(r.box.ap_class_index):
        cid = int(cls_id)
        per_class[CLASS_NAMES[cid]] = {
            "class_id": cid,
            "instances": int(inst_counts.get(cid, 0)),
            "P": round(float(r.box.p[idx]) * 100, 2),
            "R": round(float(r.box.r[idx]) * 100, 2),
            "AP50": round(float(r.box.ap50[idx]) * 100, 2),
            "AP50_95": round(float(r.box.ap[idx]) * 100, 2),
        }

    out = {
        "tag": subset_tag,
        "split": split_name,
        "n_images": len(img_files),
        "n_unique_sources": n_sources,
        "total_instances": sum(inst_counts.values()),
        "P": round(p * 100, 2),
        "R": round(rc * 100, 2),
        "F1": round(f1 * 100, 2),
        "mAP50": round(float(r.box.map50) * 100, 2),
        "mAP50_95": round(float(r.box.map) * 100, 2),
        "n_eval_classes": len(r.box.ap_class_index),
        "per_class": per_class,
    }
    print(json.dumps({k: v for k, v in out.items() if k != "per_class"}), flush=True)
    return out


def main():
    results = {}
    for split_name, short in [("valid", "val"), ("test_internal", "test")]:
        all_imgs = sorted(glob.glob(os.path.join(DATA_DIR, split_name, "images", "*")))
        pub_imgs = [f for f in all_imgs if os.path.basename(f).startswith("public__")]
        priv_imgs = [f for f in all_imgs if os.path.basename(f).startswith("private__")]

        results[f"{short}_full"] = run_eval(split_name, f"{short}_full", all_imgs)
        results[f"{short}_public"] = run_eval(split_name, f"{short}_public", pub_imgs)
        results[f"{short}_private"] = run_eval(split_name, f"{short}_private", priv_imgs)

    with open(os.path.join(OUT_DIR, "results.json"), "w") as f:
        json.dump(results, f, indent=2)

    with open(os.path.join(OUT_DIR, "summary.csv"), "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["subset", "split", "n_images", "n_unique_sources", "total_instances", "n_eval_classes", "P", "R", "F1", "mAP50", "mAP50_95"])
        for key, item in results.items():
            writer.writerow([
                key,
                item["split"],
                item["n_images"],
                item["n_unique_sources"],
                item["total_instances"],
                item["n_eval_classes"],
                item["P"],
                item["R"],
                item["F1"],
                item["mAP50"],
                item["mAP50_95"],
            ])

    # Per-class comparison between val_full and test_full
    with open(os.path.join(OUT_DIR, "per_class_comparison.csv"), "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "class_id", "class_name",
            "val_inst", "val_P", "val_R", "val_AP50",
            "test_inst", "test_P", "test_R", "test_AP50",
            "delta_P_test_minus_val",
        ])
        val_pc = results["val_full"]["per_class"]
        test_pc = results["test_full"]["per_class"]
        for cid, cname in sorted(CLASS_NAMES.items()):
            vp = val_pc.get(cname, {})
            tp = test_pc.get(cname, {})
            dp = round(tp.get("P", 0) - vp.get("P", 0), 2) if (vp and tp) else ""
            writer.writerow([
                cid, cname,
                vp.get("instances", 0), vp.get("P", ""), vp.get("R", ""), vp.get("AP50", ""),
                tp.get("instances", 0), tp.get("P", ""), tp.get("R", ""), tp.get("AP50", ""),
                dp,
            ])

    print("Saved outputs to:", OUT_DIR)


if __name__ == "__main__":
    main()

