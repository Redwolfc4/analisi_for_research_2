# Task 1.1.1 — Real Independent `gunkan_nori` Test Set Report

**Status:** `BLOCKED` (Pending Real Independent Human-Captured Test Data)  
**Target Class:** `gunkan_nori` (Class ID `13`)

---

## 1. Gap Statement

Following the Phase 1 remediation of `sushi_v7_remediated/test_internal` (where 14 `gunkan_nori` annotations were corrected to `tobiko_gunkan` pending human sign-off), `test_internal` contains **`0` ground-truth instances** of `gunkan_nori`. Meanwhile, `sushi_v7_remediated/valid` contains `34` instances across `34` images, where `E9_D_synthetic_expansion` achieves **99.16% AP50**.

An independent real-world test set (`test_external_gunkan_nori`) is required to empirically validate `gunkan_nori` generalization outside `valid`.

## 2. Local Data Exhaustion Check

All local data sources in the workspace were checked:
1. `backend/data/sushiportion_bench_real/images/`: **0 files** (directory is empty; only `FORM_PENGUKURAN_SUSHI_AKTUAL.csv` template exists).
2. `sushi-4.v6i.yolov8.zip` (Public10, CC BY 4.0): does not contain `gunkan_nori`.
3. `sushi.v1i.yolov8.zip` (Private11): already split across `sushi_v7_remediated` (`train`, `valid`, `test_internal`); reusing `valid` or `train` images as an external test set would introduce data leakage and invalidate independence.
4. Synthetic images (`syn_gunkan_nori_01.jpg`, etc.): strictly prohibited from serving as empirical ground truth in real test evaluation.

## 3. Scientific Decision & Next Action

- **Status:** **`BLOCKED`** — No uncontaminated real `gunkan_nori` images are available locally.
- **Compliance:** No synthetic images, `valid` split images, or unverified web-scraped images were substituted.
- **Required for Phase 2 Closure:** Capture 20–50 new real-world `gunkan_nori` photographs (from a separate session/camera angle), annotate with `gunkan_nori` (class `13`), place in `backend/data/sushiportion_bench_real/images/`, and run standalone evaluation with `E9_D_synthetic_expansion`.

