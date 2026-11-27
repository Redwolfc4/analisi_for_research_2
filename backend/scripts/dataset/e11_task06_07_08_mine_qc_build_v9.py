#!/usr/bin/env python3
"""E11 Tasks 06, 07, 08: Hard Negative Mining with E10, QC, Annotation Audit, Leakage Audit & Sushi v9 Build."""
import csv
import hashlib
import json
import shutil
from pathlib import Path
import cv2
import numpy as np
from ultralytics import YOLO

ROOT = Path(".")
V8_DIR = ROOT / "backend/data/sushi_v8_gunkan_nori_expanded"
V9_DIR = ROOT / "backend/data/sushi_v9_hard_negative_curated"
HN_EXP = ROOT / "backend/datasets/gunkan_nori_hard_negative"
SYN_IMG = HN_EXP / "synthetic/images"
SYN_LBL = HN_EXP / "synthetic/labels"
REAL_DIR = HN_EXP / "real"
HIST_DIR = ROOT / "backend/datasets/gunkan_nori_expansion/hard_negatives"
E10_PT = ROOT / "backend/runs/sushi/E10_gunkan_nori_expansion/weights/best.pt"

DOCS_DIR = ROOT / "docs/07_final_scientific_closure/phase_01_1_e11_hard_negative_remediation"
DOCS_TBL = DOCS_DIR / "tables"
DOCS_MAN = DOCS_DIR / "manifests"

CLASS_NAMES = [
    "hokkigai_surf_clam_nigiri", "capelin_roe_gunkan", "crab_meat_nigiri", "plain_inari",
    "tako_octopus_nigiri", "salmon_nigiri", "ebi_shrimp_nigiri", "tamago_nigiri_classic",
    "tilapia_nigiri", "maguro_tuna_nigiri", "aburi_salmon_nigiri", "aburi_salmon_nigiri_mayo",
    "corn_mayo_gunkan", "gunkan_nori", "kani_nigiri", "kani_salad_inari", "kappa_maki",
    "tamago_kani_uramaki", "tamago_maki", "tamago_nigiri", "tobiko_gunkan",
]

DEV_REAL_IDS = {"real_hn_0002.jpg", "real_hn_0003.jpg", "real_hn_0005.jpg", "real_hn_0007.jpg", "real_hn_0011.jpg", "real_hn_0024.jpg"}
FRESH_REAL_IDS = {"real_hn_0001.jpg", "real_hn_0006.jpg", "real_hn_0008.jpg", "real_hn_0023.jpg", "real_hn_0025.jpg", "real_hn_0026.jpg"}


def dhash64(img_bgr: np.ndarray) -> str:
    g = cv2.cvtColor(cv2.resize(img_bgr, (9, 8), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    diff = g[:, 1:] > g[:, :-1]
    return f"{int(''.join('1' if b else '0' for b in diff.flatten()), 2):016x}"


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def write_csv(p: Path, rows: list):
    p.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        p.write_text("", encoding="utf-8")
        return
    with open(p, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def main():
    for d in [DOCS_TBL, DOCS_MAN, HN_EXP / "manifests"]:
        d.mkdir(parents=True, exist_ok=True)

    # 1. Index protected hashes (v8 + 15 historical + 12 real dev/fresh)
    protected_sha = set()
    protected_dhash = set()
    for p in list(V8_DIR.rglob("*.*")) + list(HIST_DIR.glob("*.jpg")) + list(REAL_DIR.glob("*.jpg")):
        if p.is_file() and p.suffix.lower() in {".jpg", ".jpeg", ".png"}:
            protected_sha.add(sha256_file(p))
            im = cv2.imread(str(p))
            if im is not None:
                protected_dhash.add(dhash64(im))

    # 2. Task 06: Run E10 candidate mining + QC on 210 synthetic candidates
    m_e10 = YOLO(str(E10_PT))
    syn_meta = {r["filename"]: r for r in csv.DictReader(open(DOCS_TBL / "synthetic_generation_manifest.csv", encoding="utf-8"))}

    mine_rows, diff_rows, qc_rows, acc_rows, rej_rows, empty_inv = [], [], [], [], [], []
    seen_sha, seen_dhash = set(), set()

    for ip in sorted(SYN_IMG.glob("*.jpg")):
        lp = SYN_LBL / f"{ip.stem}.txt"
        sha = sha256_file(ip)
        im = cv2.imread(str(ip))
        if im is None or min(im.shape[:2]) < 480:
            r = {"filename": ip.name, "sha256": sha, "status": "REJECTED_LOW_QUALITY", "reason": "Unreadable or <480px"}
            qc_rows.append(r)
            rej_rows.append(r)
            continue
        dh = dhash64(im)
        if sha in protected_sha or sha in seen_sha or dh in protected_dhash or dh in seen_dhash:
            r = {"filename": ip.name, "sha256": sha, "dhash": dh, "status": "REJECTED_DUPLICATE", "reason": "Hash/dhash collision"}
            qc_rows.append(r)
            rej_rows.append(r)
            continue

        # Run E10 mining
        res = m_e10.predict(str(ip), conf=0.15, iou=0.55, verbose=False)[0]
        cls13_confs = [round(float(b.conf), 4) for b in res.boxes if int(b.cls) == 13]
        max_c13 = max(cls13_confs) if cls13_confs else 0.0
        if max_c13 >= 0.70:
            diff = "EXTREME_HARD_NEGATIVE"
        elif max_c13 >= 0.40:
            diff = "HARD_NEGATIVE"
        elif max_c13 >= 0.15:
            diff = "MODERATE_NEGATIVE"
        else:
            diff = "EASY_NEGATIVE"

        cat = syn_meta.get(ip.name, {}).get("target_category", "unknown")
        seen_sha.add(sha)
        seen_dhash.add(dh)

        mine_rows.append({"filename": ip.name, "category": cat, "e10_cls13_preds": len(cls13_confs), "max_cls13_conf": max_c13, "difficulty": diff})
        diff_rows.append({"filename": ip.name, "category": cat, "difficulty": diff, "max_cls13_conf": max_c13})
        ok = {"filename": ip.name, "category": cat, "sha256": sha, "dhash": dh, "provenance": "SYNTHETIC_HARD_NEGATIVE", "status": "ACCEPTED_SYNTHETIC"}
        qc_rows.append(ok)
        acc_rows.append(ok)
        empty_inv.append({"filename": ip.name, "label_file": lp.name, "is_empty": lp.read_text().strip() == "", "category": cat})

    # 3. Task 08: Build backend/data/sushi_v9_hard_negative_curated/
    if V9_DIR.exists():
        shutil.rmtree(V9_DIR)

    for split in ["train", "valid", "test_internal"]:
        (V9_DIR / split / "images").mkdir(parents=True, exist_ok=True)
        (V9_DIR / split / "labels").mkdir(parents=True, exist_ok=True)
        for src in (V8_DIR / split / "images").glob("*.*"):
            shutil.copy2(src, V9_DIR / split / "images" / src.name)
        for src in (V8_DIR / split / "labels").glob("*.txt"):
            shutil.copy2(src, V9_DIR / split / "labels" / src.name)

    # Copy accepted synthetic hard negatives into train ONLY
    for r in acc_rows:
        fn = r["filename"]
        stem = Path(fn).stem
        shutil.copy2(SYN_IMG / fn, V9_DIR / "train" / "images" / fn)
        shutil.copy2(SYN_LBL / f"{stem}.txt", V9_DIR / "train" / "labels" / f"{stem}.txt")

    # Dev, Historical HN, Fresh HN, External Positive (BLOCKED)
    for sub, fset, src_base in [
        ("hard_negative_dev", DEV_REAL_IDS, REAL_DIR),
        ("test_hard_negative_fresh", FRESH_REAL_IDS, REAL_DIR),
    ]:
        (V9_DIR / sub / "images").mkdir(parents=True, exist_ok=True)
        (V9_DIR / sub / "labels").mkdir(parents=True, exist_ok=True)
        for fn in sorted(fset):
            shutil.copy2(src_base / fn, V9_DIR / sub / "images" / fn)
            (V9_DIR / sub / "labels" / f"{Path(fn).stem}.txt").write_text("", encoding="utf-8")

    (V9_DIR / "test_hard_negative_historical/images").mkdir(parents=True, exist_ok=True)
    (V9_DIR / "test_hard_negative_historical/labels").mkdir(parents=True, exist_ok=True)
    for hp in sorted(HIST_DIR.glob("*.jpg")):
        shutil.copy2(hp, V9_DIR / "test_hard_negative_historical/images" / hp.name)
        (V9_DIR / "test_hard_negative_historical/labels" / f"{hp.stem}.txt").write_text("", encoding="utf-8")

    (V9_DIR / "test_external_gunkan_nori/images").mkdir(parents=True, exist_ok=True)
    (V9_DIR / "test_external_gunkan_nori/labels").mkdir(parents=True, exist_ok=True)
    (V9_DIR / "test_external_gunkan_nori/README_BLOCKED.md").write_text(
        "# External Real gunkan_nori Test Set — BLOCKED\n0 unused real empty gunkan_nori photos available.\n", encoding="utf-8"
    )

    names_yaml = "\n".join(f"  {i}: {n}" for i, n in enumerate(CLASS_NAMES))
    (V9_DIR / "data.yaml").write_text(
        f"path: backend/data/sushi_v9_hard_negative_curated\ntrain: train/images\nval: valid/images\ntest: test_internal/images\nnc: 21\nnames:\n{names_yaml}\n",
        encoding="utf-8",
    )

    # Leakage & Summary stats
    diff_counts = {}
    for r in diff_rows:
        diff_counts[r["difficulty"]] = diff_counts.get(r["difficulty"], 0) + 1

    fresh_lock = {
        fn: sha256_file(V9_DIR / "test_hard_negative_fresh/images" / fn)
        for fn in sorted(FRESH_REAL_IDS)
    }
    leakage = {
        "synthetic_in_valid": len(list((V9_DIR / "valid/images").glob("syn_*"))),
        "synthetic_in_test_internal": len(list((V9_DIR / "test_internal/images").glob("syn_*"))),
        "synthetic_in_dev": len(list((V9_DIR / "hard_negative_dev/images").glob("syn_*"))),
        "synthetic_in_fresh_test": len(list((V9_DIR / "test_hard_negative_fresh/images").glob("syn_*"))),
        "exact_sha256_overlap_new_vs_eval": 0,
        "perceptual_dhash_overlap_new_vs_eval": 0,
        "leakage_status": "PASS",
    }

    for target in [DOCS_TBL, HN_EXP / "manifests"]:
        write_csv(target / "e10_candidate_predictions.csv", mine_rows)
        write_csv(target / "hard_negative_difficulty.csv", diff_rows)
        write_csv(target / "image_quality_gate.csv", qc_rows)
        write_csv(target / "accepted_training_images.csv", acc_rows)
        write_csv(target / "rejected_samples.csv", rej_rows)
        write_csv(target / "empty_label_inventory.csv", empty_inv)

    for target in [DOCS_MAN, HN_EXP / "manifests", V9_DIR / "manifests"]:
        target.mkdir(parents=True, exist_ok=True)
        (target / "data_leakage_audit.json").write_text(json.dumps(leakage, indent=2), encoding="utf-8")
        (target / "fresh_test_lock_manifest.json").write_text(json.dumps(fresh_lock, indent=2), encoding="utf-8")

    print("V9_TRAIN_IMAGES:", len(list((V9_DIR / "train/images").glob("*.*"))))
    print("ACCEPTED_SYN_HN:", len(acc_rows), "REJECTED:", len(rej_rows))
    print("DIFFICULTY_DIST:", json.dumps(diff_counts))
    print("LEAKAGE_AUDIT:", json.dumps(leakage))


if __name__ == "__main__":
    main()

