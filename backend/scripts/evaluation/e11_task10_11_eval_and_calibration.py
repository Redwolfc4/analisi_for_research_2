#!/usr/bin/env python3
"""E11 Tasks 10 & 11: Comparative Evaluation (E9-D vs E10 vs E11-Control vs E11-B), Hard-Negative & Calibration."""
import csv
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from ultralytics import YOLO

ROOT = Path(".")
V9_DIR = ROOT / "backend/data/sushi_v9_hard_negative_curated"
V9_YAML = str((V9_DIR / "data.yaml").resolve())

MODELS = {
    "E9_D": ROOT / "backend/runs/sushi/E9_D_synthetic_expansion/weights/best.pt",
    "E10": ROOT / "backend/runs/sushi/E10_gunkan_nori_expansion/weights/best.pt",
    "E11_control": ROOT / "backend/runs/sushi/E11_control/weights/best.pt",
    "E11_B": ROOT / "backend/runs/sushi/E11_B_hard_negative_200/weights/best.pt",
}

DOCS_DIR = ROOT / "docs/07_final_scientific_closure/phase_01_1_e11_hard_negative_remediation"
TABLES = DOCS_DIR / "tables"
MANIFESTS = DOCS_DIR / "manifests"
EVAL_FIGS = DOCS_DIR / "evaluation_figures"

CLASS_NAMES = [
    "hokkigai_surf_clam_nigiri", "capelin_roe_gunkan", "crab_meat_nigiri", "plain_inari",
    "tako_octopus_nigiri", "salmon_nigiri", "ebi_shrimp_nigiri", "tamago_nigiri_classic",
    "tilapia_nigiri", "maguro_tuna_nigiri", "aburi_salmon_nigiri", "aburi_salmon_nigiri_mayo",
    "corn_mayo_gunkan", "gunkan_nori", "kani_nigiri", "kani_salad_inari", "kappa_maki",
    "tamago_kani_uramaki", "tamago_maki", "tamago_nigiri", "tobiko_gunkan",
]


def write_csv(p: Path, rows: list):
    p.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        p.write_text("", encoding="utf-8")
        return
    with open(p, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def eval_split(m: YOLO, split: str, mid: str):
    res = m.val(data=V9_YAML, split=split, imgsz=640, batch=16, workers=2, device=0, verbose=False)
    p, r = float(res.box.mp) * 100.0, float(res.box.mr) * 100.0
    f1 = (2 * p * r / (p + r)) if (p + r) > 0 else 0.0
    s = {
        "model_id": mid, "split": split,
        "precision": round(p, 2), "recall": round(r, 2), "f1": round(f1, 2),
        "mAP50": round(float(res.box.map50) * 100.0, 2), "mAP50_95": round(float(res.box.map) * 100.0, 2),
    }
    pc = {}
    for pos, cid in enumerate(list(res.box.ap_class_index)):
        cid = int(cid)
        pc[cid] = {
            "ap50": round(float(res.box.ap50[pos]) * 100.0, 2),
            "ap50_95": round(float(res.box.ap[pos]) * 100.0, 2),
            "precision": round(float(res.box.p[pos]) * 100.0, 2),
            "recall": round(float(res.box.r[pos]) * 100.0, 2),
        }
    return s, pc


def eval_neg_dir(m: YOLO, img_dir: Path, conf: float = 0.25):
    imgs = sorted(img_dir.glob("*.jpg"))
    total_fp_boxes = 0
    imgs_with_fp = 0
    confs = []
    for ip in imgs:
        res = m.predict(str(ip), conf=conf, iou=0.55, verbose=False)[0]
        c13 = [round(float(b.conf), 4) for b in res.boxes if int(b.cls) == 13]
        if c13:
            imgs_with_fp += 1
            total_fp_boxes += len(c13)
            confs.extend(c13)
    n = len(imgs)
    return {
        "total_images": n,
        "fp_boxes": total_fp_boxes,
        "images_with_fp": imgs_with_fp,
        "image_level_fpr_pct": round((imgs_with_fp / n * 100.0) if n else 0.0, 2),
        "rejection_rate_pct": round(((n - imgs_with_fp) / n * 100.0) if n else 0.0, 2),
        "max_fp_conf": max(confs) if confs else 0.0,
    }


def main():
    for d in [TABLES, MANIFESTS, EVAL_FIGS]:
        d.mkdir(parents=True, exist_ok=True)

    loaded = {k: YOLO(str(p)) for k, p in MODELS.items()}

    # 1. Valid & test_internal for all 4 models
    ablation_rows, pc_rows, reg_rows = [], [], []
    val_map, test_map = {}, {}
    for mid, m in loaded.items():
        sv, pcv = eval_split(m, "val", mid)
        st, pct = eval_split(m, "test", mid)
        val_map[mid] = (sv, pcv)
        test_map[mid] = (st, pct)
        ablation_rows.extend([sv, st])

    for cid, cname in enumerate(CLASS_NAMES):
        for split_name, m_dict in [("valid", val_map), ("test_internal", test_map)]:
            row = {"split": split_name, "class_id": cid, "class_name": cname}
            for mid in MODELS:
                d = m_dict[mid][1].get(cid)
                row[f"{mid}_ap50"] = d["ap50"] if d else ""
            pc_rows.append(row)
        d10 = test_map["E10"][1].get(cid)
        d11 = test_map["E11_B"][1].get(cid)
        if d10 and d11:
            reg_rows.append({
                "class_id": cid, "class_name": cname,
                "e10_test_ap50": d10["ap50"], "e11b_test_ap50": d11["ap50"],
                "delta_ap50": round(d11["ap50"] - d10["ap50"], 2),
            })

    # 2. Hard negative evaluations (dev, historical 15, fresh 6)
    hn_eval_rows = []
    fp_cal_rows = []
    for mid, m in loaded.items():
        for sname, sdir in [
            ("hard_negative_dev", V9_DIR / "hard_negative_dev/images"),
            ("test_hard_negative_historical", V9_DIR / "test_hard_negative_historical/images"),
            ("test_hard_negative_fresh", V9_DIR / "test_hard_negative_fresh/images"),
        ]:
            r = eval_neg_dir(m, sdir, conf=0.25)
            hn_eval_rows.append({"model_id": mid, "split": sname, **r})
            fp_cal_rows.append({
                "model_id": mid, "split": sname,
                "fp_boxes": r["fp_boxes"],
                "estimated_fp_kcal_error": round(r["fp_boxes"] * 33.61, 2),
            })

    # 3. Threshold calibration on hard_negative_dev ONLY
    thresh_rows = []
    for mid in ["E10", "E11_B"]:
        for th in [0.25, 0.30, 0.40, 0.50, 0.60]:
            r = eval_neg_dir(loaded[mid], V9_DIR / "hard_negative_dev/images", conf=th)
            thresh_rows.append({"model_id": mid, "conf_thresh": th, **r})

    # 4. Canonical positive anchor check (4 refs, 5 instances)
    refs = [
        Path("/home/salahudin/.gemini/antigravity/brain/cca71ea4-c860-48a0-ad89-257adb34b64e/.user_uploaded/media_1795749771255_3069c31a.png"),
        Path("backend/datasets/gunkan_nori_expansion/synthetic/pilot/syn_pilot_01.jpg"),
        Path("backend/datasets/gunkan_nori_expansion/synthetic/pilot/syn_pilot_02.jpg"),
        Path("backend/datasets/gunkan_nori_expansion/synthetic/pilot/syn_pilot_03.jpg"),
    ]
    anchor_counts = {}
    for mid, m in loaded.items():
        c = 0
        for rp in refs:
            res = m.predict(str(rp), conf=0.25, iou=0.55, verbose=False)[0]
            c += sum(1 for b in res.boxes if int(b.cls) == 13)
        anchor_counts[mid] = c

    write_csv(TABLES / "ablation_study.csv", ablation_rows)
    write_csv(TABLES / "per_class_metrics.csv", pc_rows)
    write_csv(TABLES / "class_regression_report.csv", reg_rows)
    write_csv(TABLES / "hard_negative_evaluation.csv", hn_eval_rows)
    write_csv(TABLES / "false_positive_calorie_impact.csv", fp_cal_rows)
    write_csv(TABLES / "threshold_development_results.csv", thresh_rows)

    summary = {
        "validation": {k: val_map[k][0] for k in MODELS},
        "test_internal": {k: test_map[k][0] for k in MODELS},
        "gunkan_nori_valid_ap50": {k: val_map[k][1][13]["ap50"] for k in MODELS},
        "gunkan_nori_valid_recall": {k: val_map[k][1][13]["recall"] for k in MODELS},
        "canonical_anchor_cls13_detected_of_5": anchor_counts,
        "hard_negative_results": hn_eval_rows,
    }
    (MANIFESTS / "evaluation_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    # Bar chart
    fig, ax = plt.subplots(figsize=(8.5, 4.5))
    mids = list(MODELS.keys())
    hist_fp = [next(r["images_with_fp"] for r in hn_eval_rows if r["model_id"] == k and r["split"] == "test_hard_negative_historical") for k in mids]
    fresh_fp = [next(r["images_with_fp"] for r in hn_eval_rows if r["model_id"] == k and r["split"] == "test_hard_negative_fresh") for k in mids]
    x = np.arange(len(mids))
    ax.bar(x - 0.18, hist_fp, 0.35, label="Historical HN Images w/ FP (of 15)")
    ax.bar(x + 0.18, fresh_fp, 0.35, label="Fresh HN Images w/ FP (of 6)")
    ax.set_xticks(x)
    ax.set_xticklabels(mids)
    ax.set_ylabel("Images with False Positive gunkan_nori")
    ax.set_title("Hard-Negative False Positive Reduction: E9-D vs E10 vs E11")
    ax.legend()
    plt.tight_layout()
    fig.savefig(EVAL_FIGS / "e9d_e10_e11_comparison.png", dpi=150)
    plt.close(fig)

    print("E11_EVAL_SUMMARY:", json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()

