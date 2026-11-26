# 03 — Comprehensive Dataset Integrity & Class Distribution Audit

**Task:** Task 1.2  
**Dataset Audited:** `backend/data/sushi_v6_curated/`  
**Status:** WARNING (Class Imbalance & 9 Empty Hard-Negative/Blank Labels)

---

## 1. Split & File Integrity Summary
- **Train:** 2,380 images / 2,380 labels
- **Valid:** 582 images / 582 labels
- **Test Internal:** 484 images / 484 labels
- **Corrupted Images:** 0
- **Missing / Orphan Labels:** 0
- **Invalid Class IDs / Zero-Area / Out-of-Bound Boxes:** 0
- **Empty Annotations:** 9 files (6 intentional `neg_platter_*` hard negatives + 3 empty `WIN_20260701_..._0077` frames in `train`).

## 2. Class Distribution & Imbalance Findings
- **Most Frequent Class (`train`):** `kappa_maki` (984 objects)
- **Least Frequent Class (`train`):** `tamago_nigiri_classic` (18 objects)
- **Imbalance Ratio (Max/Min):** `54.67 : 1`
- **Minority Classes (<150 `train` objects):**
  - `tamago_nigiri_classic`: 18 train objects (8 test objects)
  - `gunkan_nori`: 82 train objects (34 valid, 14 test objects)

## 3. Evidence Artifacts
- `tables/dataset_manifest.csv`
- `tables/class_distribution.csv`
- `tables/invalid_annotations.csv`
- `manifests/dataset_lineage.json`
- `manifests/class_imbalance_report.json`

