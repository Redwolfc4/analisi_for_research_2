# Task 09 — Independent Evaluation & E9-D vs E10 Comparison Report

**Evidence:** `manifests/evaluation_summary.json`, `tables/e9_vs_e10_comparison.csv`, `tables/per_class_metrics.csv`, `tables/class_regression_report.csv`, `evaluation_figures/e9d_vs_e10_comparison.png`

## 1. Overall Comparison

| Split | Metric | E9-D | E10 | Delta |
|---|---|---:|---:|---:|
| `valid` (`549` imgs) | Precision | `85.93%` | `86.88%` | `+0.95%` |
| `valid` (`549` imgs) | Recall | `95.79%` | `95.92%` | `+0.13%` |
| `valid` (`549` imgs) | F1 | `90.59%` | `91.18%` | `+0.59%` |
| `valid` (`549` imgs) | mAP50 | `93.63%` | `93.58%` | `-0.05%` |
| `valid` (`549` imgs) | mAP50-95 | `76.65%` | `76.99%` | `+0.34%` |
| `valid` (`34` inst) | `gunkan_nori` AP50 | `99.16%` | `98.27%` | `-0.89%` |
| `test_internal` (`484` imgs, 20 cls) | Precision | `91.99%` | `94.79%` | `+2.80%` |
| `test_internal` (`484` imgs, 20 cls) | Recall | `94.39%` | `94.72%` | `+0.33%` |
| `test_internal` (`484` imgs, 20 cls) | F1 | `93.18%` | `94.76%` | `+1.58%` |
| `test_internal` (`484` imgs, 20 cls) | mAP50 | `97.00%` | `96.95%` | `-0.05%` |
| `test_internal` (`484` imgs, 20 cls) | mAP50-95 | `76.71%` | `76.38%` | `-0.33%` |
| `test_external_gunkan_nori` | Real Independent Test | `BLOCKED` | `BLOCKED` | `0` real imgs |

