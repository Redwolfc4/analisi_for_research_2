# 11 — E8 vs. E9 Comparative & Ablation Analysis

**Task:** Task 1.10  
**Selected Candidate (Strict Validation Policy):** `E9_D_synthetic_expansion` (`valid mAP@50 = 93.64%`)  

---

## 1. Ablation Contributions (Clean-Lineage E9 Progression)
1. **Leakage & Annotation Remediation (`E9-Control`):** Achieved `96.97%` test mAP@50 from scratch (`yolov8n.pt`) and boosted `plain_inari` AP50 from `80.49%` (E8) to **`95.31%`** (+14.82 pp).
2. **Controlled Minority Augmentation (`E9-C`):** Improved `valid` mAP@50 (`92.97%` → `93.23%`), achieved highest `valid gunkan_nori` AP50 (**`99.36%`**), and highest `test_internal` mAP@50 (**`97.47%`**, `plain_inari = 94.21%`).
3. **Synthetic Pilot Addition (`E9-D`):** Achieved highest `valid` mAP@50 (**`93.64%`**), driving selection under the pre-registered validation-based selection policy. On `test_internal`, `E9-D` achieved `97.00%` mAP@50 (`+0.07 pp` vs E8) and `plain_inari = 88.59%` (`+8.10 pp` vs E8), while showing mild class regression (`-4.48 pp` on `aburi_salmon_nigiri`, `-4.50 pp` on `aburi_salmon_nigiri_mayo`).
4. **Class Balancing Oversampling (`E9-E`):** `valid` mAP@50 `93.52%`, `test` mAP@50 `97.02%` (`plain_inari = 93.67%`).

## 2. Synthetic-to-Real Honest Assessment
- Adding the 3 `ACCEPTED_SYNTHETIC` pilot images + synthetic train-only augmentations improved `valid` mAP@50 by `+0.41 pp` over `E9-C`, demonstrating positive validation signal, while `E9-C` generalized slightly better on `test_internal` (`97.47%` vs `97.00%`). Both are preserved and documented transparently.

## 3. Evidence Artifacts
- `tables/ablation_study.csv`
- `tables/per_class_metrics.csv`
- `tables/class_regression_report.csv`
- `manifests/model_comparison.json`

