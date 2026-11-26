# 10 — Independent Model Evaluation Report

**Task:** Task 1.9  
**Evaluation Dataset:** `backend/data/sushi_v7_remediated/` (`valid`: 549 real images; `test_internal`: 484 real images, 2,083 instances)  
**Synthetic Contamination in Eval Splits:** 0%  

---

## 1. Comparative Evaluation Results (`sushi_v7_remediated`)

| Model | Lineage | Val mAP@50 | Val `gunkan_nori` AP50 | Test mAP@50 | Test mAP@50-95 | Test Precision | Test Recall | Test F1 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| **E8 Baseline** | Historical (`E7`→`E8`) | 93.99% | 99.19% | 96.93% | 78.03% | 94.68% | 96.07% | 95.37% |
| **E9-Control** | Clean `yolov8n.pt` | 92.97% | 98.87% | 96.97% | 77.22% | 94.62% | 91.60% | 93.09% |
| **E9-C (Augmentation)** | Clean `yolov8n.pt` | 93.23% | **99.36%** | **97.47%** | **77.53%** | 94.33% | 93.96% | **94.15%** |
| **E9-D (Synthetic Pilot)** | Clean `yolov8n.pt` | **93.64%** | 99.16% | 97.00% | 76.70% | 91.99% | **94.39%** | 93.18% |
| **E9-E (Class Balanced)** | Clean `yolov8n.pt` | 93.52% | 99.16% | 97.02% | 77.55% | 94.03% | 93.42% | 93.73% |

## 2. Methodological Notes
- `test_internal` had 0 true `gunkan_nori` instances after the 14 mislabeled `tobiko_gunkan` boxes were corrected (`13 -> 20`). Consequently, `gunkan_nori` generalization is evaluated on the clean `valid` split (`99.16%`–`99.36%` AP50).
- All evidence is preserved in `backend/runs/sushi/evaluation_report_phase01/evaluation_summary.json` and `tables/per_class_metrics.csv`.

