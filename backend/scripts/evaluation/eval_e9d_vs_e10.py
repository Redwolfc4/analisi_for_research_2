#!/usr/bin/env python3
"""Tasks 09 & 10: Comprehensive E9-D vs E10 Evaluation, Class Regression, Real Hard-Negative & Robustness Suite."""
import csv
import json
import time
from pathlib import Path
import cv2
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from ultralytics import YOLO

from backend.machine_learning.calorie_service import CalorieEstimationService

DATA_YAML = str(Path("backend/data/sushi_v8_gunkan_nori_expanded/data.yaml").resolve())
E9D_PT = Path("backend/runs/sushi/E9_D_synthetic_expansion/weights/best.pt")
E10_PT = Path("backend/runs/sushi/E10_gunkan_nori_expansion/weights/best.pt")

DOCS_DIR = Path("docs/07_final_scientific_closure/phase_01_1_gunkan_nori_expansion")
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


def eval_split(model: YOLO, split: str, model_id: str):
    res = model.val(data=DATA_YAML, split=split, imgsz=640, batch=16, workers=2, device=0, verbose=False)
    p = float(res.box.mp) * 100.0
    r = float(res.box.mr) * 100.0
    f1 = (2 * p * r / (p + r)) if (p + r) > 0 else 0.0
    summary = {
        "model_id": model_id,
        "split": split,
        "precision": round(p, 2),
        "recall": round(r, 2),
        "f1": round(f1, 2),
        "mAP50": round(float(res.box.map50) * 100.0, 2),
        "mAP50_95": round(float(res.box.map) * 100.0, 2),
    }
    ap_cls_idx = list(res.box.ap_class_index)
    per_cls = {}
    for pos, cid in enumerate(ap_cls_idx):
        cid = int(cid)
        per_cls[cid] = {
            "ap50": round(float(res.box.ap50[pos]) * 100.0, 2),
            "ap50_95": round(float(res.box.ap[pos]) * 100.0, 2),
            "precision": round(float(res.box.p[pos]) * 100.0, 2),
            "recall": round(float(res.box.r[pos]) * 100.0, 2),
        }
    return summary, per_cls


def write_csv(path: Path, rows: list):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def main():
    for d in [TABLES, MANIFESTS, EVAL_FIGS]:
        d.mkdir(parents=True, exist_ok=True)

    m_e9d = YOLO(str(E9D_PT))
    m_e10 = YOLO(str(E10_PT))

    # 1. Evaluate valid and test_internal
    s_e9d_val, pc_e9d_val = eval_split(m_e9d, "val", "E9_D_synthetic_expansion")
    s_e10_val, pc_e10_val = eval_split(m_e10, "val", "E10_gunkan_nori_expansion")
    s_e9d_test, pc_e9d_test = eval_split(m_e9d, "test", "E9_D_synthetic_expansion")
    s_e10_test, pc_e10_test = eval_split(m_e10, "test", "E10_gunkan_nori_expansion")

    # 2. Per-class comparison & regression
    pc_rows, reg_rows = [], []
    for cid, cname in enumerate(CLASS_NAMES):
        for split_name, d9, d10 in [("valid", pc_e9d_val, pc_e10_val), ("test_internal", pc_e9d_test, pc_e10_test)]:
            m9 = d9.get(cid)
            m10 = d10.get(cid)
            status = "NOT_EVALUABLE_NO_GROUND_TRUTH" if (split_name == "test_internal" and cid == 13) else "EVALUATED"
            pc_rows.append({
                "split": split_name, "class_id": cid, "class_name": cname, "status": status,
                "e9d_ap50": m9["ap50"] if m9 else "", "e10_ap50": m10["ap50"] if m10 else "",
                "e9d_ap50_95": m9["ap50_95"] if m9 else "", "e10_ap50_95": m10["ap50_95"] if m10 else "",
            })
            if split_name == "test_internal" and m9 and m10:
                reg_rows.append({
                    "class_id": cid, "class_name": cname,
                    "e9d_ap50": m9["ap50"], "e10_ap50": m10["ap50"],
                    "delta_ap50": round(m10["ap50"] - m9["ap50"], 2),
                    "e9d_ap50_95": m9["ap50_95"], "e10_ap50_95": m10["ap50_95"],
                    "delta_ap50_95": round(m10["ap50_95"] - m9["ap50_95"], 2),
                })

    write_csv(TABLES / "per_class_metrics.csv", pc_rows)
    write_csv(TABLES / "class_regression_report.csv", reg_rows)
    write_csv(TABLES / "e9_vs_e10_comparison.csv", [s_e9d_val, s_e10_val, s_e9d_test, s_e10_test])

    # 3. Canonical empty gunkan_nori anchor check (4 refs) + Real CC Hard Negatives (15 imgs)
    refs = [
        Path("/home/salahudin/.gemini/antigravity/brain/cca71ea4-c860-48a0-ad89-257adb34b64e/.user_uploaded/media_1795749771255_3069c31a.png"),
        Path("backend/datasets/gunkan_nori_expansion/synthetic/pilot/syn_pilot_01.jpg"),
        Path("backend/datasets/gunkan_nori_expansion/synthetic/pilot/syn_pilot_02.jpg"),
        Path("backend/datasets/gunkan_nori_expansion/synthetic/pilot/syn_pilot_03.jpg"),
    ]
    rob_rows = []
    for rp in refs:
        r9 = m_e9d.predict(str(rp), conf=0.25, verbose=False)[0]
        r10 = m_e10.predict(str(rp), conf=0.25, verbose=False)[0]
        c9 = sum(1 for b in r9.boxes if int(b.cls) == 13)
        c10 = sum(1 for b in r10.boxes if int(b.cls) == 13)
        rob_rows.append({"case": rp.name, "group": "CANONICAL_ANCHOR_EMPTY_GUNKAN", "e9d_cls13_preds": c9, "e10_cls13_preds": c10})

    hn_dir = Path("backend/datasets/gunkan_nori_expansion/hard_negatives")
    for hp in sorted(hn_dir.glob("*.jpg")):
        r9 = m_e9d.predict(str(hp), conf=0.25, verbose=False)[0]
        r10 = m_e10.predict(str(hp), conf=0.25, verbose=False)[0]
        fp9 = sum(1 for b in r9.boxes if int(b.cls) == 13)
        fp10 = sum(1 for b in r10.boxes if int(b.cls) == 13)
        rob_rows.append({"case": hp.name, "group": "REAL_CC_HARD_NEGATIVE", "e9d_cls13_preds": fp9, "e10_cls13_preds": fp10})

    write_csv(TABLES / "robustness_test_cases.csv", rob_rows)

    # 4. Anti-double counting check
    cal = CalorieEstimationService()
    adc = cal.process_plate([
        {"class_id": 20, "class_name": "tobiko_gunkan", "confidence": 0.92, "bbox": [100.0, 100.0, 220.0, 220.0]},
        {"class_id": 13, "class_name": "gunkan_nori", "confidence": 0.85, "bbox": [105.0, 105.0, 215.0, 215.0]},
        {"class_id": 9, "class_name": "maguro_tuna_nigiri", "confidence": 0.91, "bbox": [300.0, 100.0, 420.0, 220.0]},
    ], method="B2")
    adc_out = {
        "input_detections": 3,
        "total_pieces_counted": adc["summary"].total_pieces_detected,
        "status": "PASS" if adc["summary"].total_pieces_detected == 2 else "FAIL",
    }
    (MANIFESTS / "anti_double_counting_results.json").write_text(json.dumps(adc_out, indent=2), encoding="utf-8")

    # 5. Summary JSON + Bar chart
    eval_summary = {
        "validation": {"E9_D": s_e9d_val, "E10": s_e10_val},
        "test_internal": {"E9_D": s_e9d_test, "E10": s_e10_test},
        "gunkan_nori_valid_ap50": {"E9_D": pc_e9d_val[13]["ap50"], "E10": pc_e10_val[13]["ap50"]},
        "canonical_anchor_cls13_detected": {
            "E9_D": sum(r["e9d_cls13_preds"] for r in rob_rows if r["group"] == "CANONICAL_ANCHOR_EMPTY_GUNKAN"),
            "E10": sum(r["e10_cls13_preds"] for r in rob_rows if r["group"] == "CANONICAL_ANCHOR_EMPTY_GUNKAN"),
        },
        "hard_negative_cls13_false_positives": {
            "E9_D": sum(r["e9d_cls13_preds"] for r in rob_rows if r["group"] == "REAL_CC_HARD_NEGATIVE"),
            "E10": sum(r["e10_cls13_preds"] for r in rob_rows if r["group"] == "REAL_CC_HARD_NEGATIVE"),
        },
        "real_external_gunkan_nori_test": "BLOCKED",
    }
    (MANIFESTS / "evaluation_summary.json").write_text(json.dumps(eval_summary, indent=2), encoding="utf-8")

    # Plot E9-D vs E10
    labels = ["Valid mAP50", "Test mAP50", "Test mAP50-95", "Gunkan Valid AP50"]
    v9 = [s_e9d_val["mAP50"], s_e9d_test["mAP50"], s_e9d_test["mAP50_95"], pc_e9d_val[13]["ap50"]]
    v10 = [s_e10_val["mAP50"], s_e10_test["mAP50"], s_e10_test["mAP50_95"], pc_e10_val[13]["ap50"]]
    x = np.arange(len(labels))
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.bar(x - 0.18, v9, 0.35, label="E9-D (Baseline)")
    ax.bar(x + 0.18, v10, 0.35, label="E10 (Gunkan Nori Expansion)")
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylim(60, 102)
    ax.set_ylabel("Score (%)")
    ax.set_title("E9-D vs E10 Evaluation Comparison")
    ax.legend()
    plt.tight_layout()
    fig.savefig(EVAL_FIGS / "e9d_vs_e10_comparison.png", dpi=150)
    plt.close(fig)

    print("EVAL_SUMMARY:", json.dumps(eval_summary, indent=2))


if __name__ == "__main__":
    main()

