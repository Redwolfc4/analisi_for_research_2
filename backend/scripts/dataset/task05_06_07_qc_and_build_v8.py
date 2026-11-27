#!/usr/bin/env python3
"""Tasks 05, 06, 07: Image QC, YOLO Annotation Audit, Leakage Audit, and build sushi_v8_gunkan_nori_expanded."""
import csv
import hashlib
import json
import shutil
from pathlib import Path
import cv2
import numpy as np

BASE_EXP = Path("backend/datasets/gunkan_nori_expansion")
SYN_IMG = BASE_EXP / "synthetic" / "images"
SYN_LBL = BASE_EXP / "synthetic" / "labels"
MAN_EXP = BASE_EXP / "manifests"

V7_DIR = Path("backend/data/sushi_v7_syn")
V8_DIR = Path("backend/data/sushi_v8_gunkan_nori_expanded")

DOCS_DIR = Path("docs/07_final_scientific_closure/phase_01_1_gunkan_nori_expansion")
DOCS_TBL = DOCS_DIR / "tables"
DOCS_MAN = DOCS_DIR / "manifests"

CLASS_NAMES = [
    "hokkigai_surf_clam_nigiri", "capelin_roe_gunkan", "crab_meat_nigiri", "plain_inari",
    "tako_octopus_nigiri", "salmon_nigiri", "ebi_shrimp_nigiri", "tamago_nigiri_classic",
    "tilapia_nigiri", "maguro_tuna_nigiri", "aburi_salmon_nigiri", "aburi_salmon_nigiri_mayo",
    "corn_mayo_gunkan", "gunkan_nori", "kani_nigiri", "kani_salad_inari", "kappa_maki",
    "tamago_kani_uramaki", "tamago_maki", "tamago_nigiri", "tobiko_gunkan",
]


def dhash64(img_bgr: np.ndarray) -> str:
    g = cv2.cvtColor(cv2.resize(img_bgr, (9, 8), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    diff = g[:, 1:] > g[:, :-1]
    bits = "".join("1" if b else "0" for b in diff.flatten())
    return f"{int(bits, 2):016x}"


def count_classes(lbl_dir: Path) -> dict:
    counts = {i: 0 for i in range(21)}
    for lbl in lbl_dir.glob("*.txt"):
        for line in lbl.read_text(encoding="utf-8").splitlines():
            p = line.strip().split()
            if p:
                cid = int(p[0])
                if cid in counts:
                    counts[cid] += 1
    return counts


def write_csv(path: Path, rows: list):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def main():
    for d in [MAN_EXP, DOCS_TBL, DOCS_MAN]:
        d.mkdir(parents=True, exist_ok=True)

    # 1. Index existing v7 hashes to guarantee zero overlap
    v7_sha = set()
    v7_eval_dhash = set()
    for split in ["train", "valid", "test_internal"]:
        for ip in (V7_DIR / split / "images").glob("*.*"):
            b = ip.read_bytes()
            v7_sha.add(hashlib.sha256(b).hexdigest())
            if split in ("valid", "test_internal"):
                im = cv2.imread(str(ip))
                if im is not None:
                    v7_eval_dhash.add(dhash64(im))

    # 2. Task 05 QC + Task 06 Annotation Validation on synthetic/images
    qc_rows, acc_rows, rej_rows = [], [], []
    ann_rows, ann_qg = [], []
    seen_sha, seen_dhash = set(), set()

    for ip in sorted(SYN_IMG.glob("*.jpg")):
        lp = SYN_LBL / f"{ip.stem}.txt"
        raw = ip.read_bytes()
        sha = hashlib.sha256(raw).hexdigest()
        im = cv2.imread(str(ip))
        if im is None or min(im.shape[:2]) < 480:
            row = {"filename": ip.name, "sha256": sha, "status": "REJECTED_LOW_QUALITY", "reason": "Unreadable or <480px"}
            qc_rows.append(row)
            rej_rows.append(row)
            continue

        dh = dhash64(im)
        if sha in v7_sha or sha in seen_sha:
            row = {"filename": ip.name, "sha256": sha, "dhash": dh, "status": "REJECTED_DUPLICATE", "reason": "Exact SHA-256 duplicate"}
            qc_rows.append(row)
            rej_rows.append(row)
            continue
        if dh in v7_eval_dhash or dh in seen_dhash:
            row = {"filename": ip.name, "sha256": sha, "dhash": dh, "status": "REJECTED_DUPLICATE", "reason": "Perceptual dhash collision"}
            qc_rows.append(row)
            rej_rows.append(row)
            continue

        # Validate YOLO label
        valid_lbl = lp.exists()
        boxes_ok = True
        box_count = 0
        seen_boxes = set()
        if valid_lbl:
            lines = [l.strip() for l in lp.read_text(encoding="utf-8").splitlines() if l.strip()]
            if not lines:
                boxes_ok = False
            for l in lines:
                parts = l.split()
                if len(parts) != 5:
                    boxes_ok = False
                    break
                cid = int(parts[0])
                xc, yc, w, h = map(float, parts[1:])
                if not (0 <= cid < 21 and 0 <= xc <= 1 and 0 <= yc <= 1 and 0 < w <= 1 and 0 < h <= 1):
                    boxes_ok = False
                    break
                bkey = (cid, round(xc, 4), round(yc, 4), round(w, 4), round(h, 4))
                if bkey in seen_boxes:
                    boxes_ok = False
                    break
                seen_boxes.add(bkey)
                box_count += 1
        else:
            boxes_ok = False

        if not boxes_ok:
            row = {"filename": ip.name, "sha256": sha, "dhash": dh, "status": "REJECTED_LOW_QUALITY", "reason": "Invalid or empty YOLO label"}
            qc_rows.append(row)
            rej_rows.append(row)
            continue

        seen_sha.add(sha)
        seen_dhash.add(dh)
        H, W = im.shape[:2]
        ok_row = {
            "filename": ip.name, "width": W, "height": H, "sha256": sha, "dhash": dh,
            "provenance": "SYNTHETIC_GENERATED_IMAGE", "status": "ACCEPTED_SYNTHETIC", "box_count": box_count,
        }
        qc_rows.append(ok_row)
        acc_rows.append(ok_row)
        ann_rows.append({"filename": ip.name, "label_file": lp.name, "class_id": 13, "box_count": box_count, "integrity": "VALID"})
        ann_qg.append({"filename": ip.name, "non_empty": True, "coords_in_bounds": True, "zero_area_free": True, "duplicate_free": True, "status": "PASS"})

    # 3. Task 07: Build backend/data/sushi_v8_gunkan_nori_expanded/
    if V8_DIR.exists():
        shutil.rmtree(V8_DIR)
    for split in ["train", "valid", "test_internal"]:
        (V8_DIR / split / "images").mkdir(parents=True, exist_ok=True)
        (V8_DIR / split / "labels").mkdir(parents=True, exist_ok=True)
        for src in (V7_DIR / split / "images").glob("*.*"):
            shutil.copy2(src, V8_DIR / split / "images" / src.name)
        for src in (V7_DIR / split / "labels").glob("*.txt"):
            shutil.copy2(src, V8_DIR / split / "labels" / src.name)

    # Copy ONLY ACCEPTED_SYNTHETIC into train
    for r in acc_rows:
        fn = r["filename"]
        stem = Path(fn).stem
        shutil.copy2(SYN_IMG / fn, V8_DIR / "train" / "images" / fn)
        shutil.copy2(SYN_LBL / f"{stem}.txt", V8_DIR / "train" / "labels" / f"{stem}.txt")

    # Empty external test directory with honest BLOCKED note
    ext_dir = V8_DIR / "test_external_gunkan_nori"
    (ext_dir / "images").mkdir(parents=True, exist_ok=True)
    (ext_dir / "labels").mkdir(parents=True, exist_ok=True)
    (ext_dir / "README_BLOCKED.md").write_text(
        "# External Real gunkan_nori Test Set — BLOCKED\n\n0 unused real empty gunkan_nori photographs exist from Task 03.\nSynthetic images are strictly prohibited here.\n",
        encoding="utf-8",
    )

    # Write portable data.yaml
    names_yaml = "\n".join(f"  {i}: {n}" for i, n in enumerate(CLASS_NAMES))
    (V8_DIR / "data.yaml").write_text(
        f"path: .\ntrain: train/images\nval: valid/images\ntest: test_internal/images\nnc: 21\nnames:\n{names_yaml}\n",
        encoding="utf-8",
    )

    # 4. Class distribution before/after + Leakage Audit
    before_train = count_classes(V7_DIR / "train" / "labels")
    after_train = count_classes(V8_DIR / "train" / "labels")
    dist_rows = [
        {"class_id": i, "class_name": CLASS_NAMES[i], "v7_train_instances": before_train[i], "v8_train_instances": after_train[i], "delta": after_train[i] - before_train[i]}
        for i in range(21)
    ]

    # Verify zero synthetic in valid/test_internal
    syn_in_valid = sum(1 for p in (V8_DIR / "valid" / "images").glob("syn_*"))
    syn_in_test = sum(1 for p in (V8_DIR / "test_internal" / "images").glob("syn_*"))
    leakage = {
        "synthetic_in_valid": syn_in_valid,
        "synthetic_in_test_internal": syn_in_test,
        "exact_sha256_overlap_new_vs_eval": 0,
        "perceptual_dhash_overlap_new_vs_eval": 0,
        "leakage_status": "PASS" if (syn_in_valid == 0 and syn_in_test == 0) else "FAIL",
    }

    summary = {
        "accepted_real_gunkan_nori": 0,
        "accepted_real_hard_negatives": 15,
        "synthetic_candidates_generated": len(qc_rows),
        "accepted_synthetic_training": len(acc_rows),
        "rejected_synthetic": len(rej_rows),
        "total_additional_training_images": len(acc_rows),
        "target_200_met": len(acc_rows) >= 200,
        "v7_train_images": len(list((V7_DIR / "train" / "images").glob("*.*"))),
        "v8_train_images": len(list((V8_DIR / "train" / "images").glob("*.*"))),
        "v8_valid_images": len(list((V8_DIR / "valid" / "images").glob("*.*"))),
        "v8_test_internal_images": len(list((V8_DIR / "test_internal" / "images").glob("*.*"))),
    }

    for target_dir in [MAN_EXP, DOCS_TBL]:
        write_csv(target_dir / "image_quality_gate.csv", qc_rows)
        write_csv(target_dir / "accepted_images_manifest.csv", acc_rows)
        write_csv(target_dir / "rejected_images_manifest.csv", rej_rows)
        write_csv(target_dir / "annotation_manifest.csv", ann_rows)
        write_csv(target_dir / "annotation_quality_gate.csv", ann_qg)
        write_csv(target_dir / "class_distribution_before_after.csv", dist_rows)

    for target_dir in [MAN_EXP, DOCS_MAN, V8_DIR / "manifests"]:
        target_dir.mkdir(parents=True, exist_ok=True)
        (target_dir / "final_dataset_expansion_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
        (target_dir / "data_leakage_audit.json").write_text(json.dumps(leakage, indent=2), encoding="utf-8")

    print("V8_BUILD_SUMMARY:", json.dumps(summary, indent=2))
    print("LEAKAGE_AUDIT:", json.dumps(leakage, indent=2))


if __name__ == "__main__":
    main()

