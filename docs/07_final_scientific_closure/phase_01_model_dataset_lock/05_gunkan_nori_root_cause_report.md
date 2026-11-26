# 05 — Gunkan Nori Root Cause & Semantic Definition Report

**Task:** Task 1.4  
**Status:** PASS (Root Cause Proven with Visual & Prediction Evidence)

---

## 1. Root Cause of `gunkan_nori` AP50 = 0% & Recall = 0%
1. **Model Actually Recognizes `train` & `valid` `gunkan_nori`:** Across 82 `train` and 34 `valid` instances, E8 predicted `gunkan_nori` with **85–95% confidence** and **IoU > 0.85** on **111 / 116** instances (`95.7%`).
2. **Confirmed Ground-Truth Mislabelling in `test_internal` (14 / 14 instances):**
   - All **14** `gunkan_nori` ground-truth boxes in `test_internal` (frames `0359, 0360, 0362, 0363, 0364, 0367`) visually depict **bright orange fish-roe `tobiko_gunkan`**, NOT plain nori gunkan!
   - E8 correctly predicted `tobiko_gunkan` on **14 / 14** of those boxes (`conf = 0.78–0.95`, `IoU = 0.85–0.94`). Because the `test_internal` label was wrong (`13` instead of `20`), all 14 predictions were scored as False Negatives for `gunkan_nori`, forcing `AP50 = 0.0%` and `Recall = 0.0%`.
3. **Zero `test_internal` Support for True Plain `gunkan_nori`:** Once the 14 mislabeled `tobiko_gunkan` boxes are corrected to `20`, `test_internal` has **0** remaining true `gunkan_nori` instances (documented transparently in Task 1.5 & 1.9).

## 2. Canonical Semantic Definition Lock
- **`gunkan_nori` (Class ID 13):** Defined canonically as **nori-wrapped gunkan sushi without distinct tobiko, capelin-roe, or corn-mayo topping** (plain/generic nori gunkan base).
- Dishes with orange roe topping MUST be labeled `tobiko_gunkan` (20) or `capelin_roe_gunkan` (1); dishes with corn mayo MUST be labeled `corn_mayo_gunkan` (12).

## 3. Evidence Artifacts
- `tables/gunkan_nori_instance_inventory.csv`
- `manifests/gunkan_nori_confusion_analysis.json`
- `figures/gunkan_nori_contact_sheet.png`
- `figures/gunkan_nori_train_vs_test.png`

