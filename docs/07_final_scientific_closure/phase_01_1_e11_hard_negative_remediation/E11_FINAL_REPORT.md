# E11 HARD NEGATIVE REMEDIATION — FINAL SCIENTIFIC REPORT

**Final Scientific Decision:** **`CONDITIONAL PASS`**  
**Active Locked Model:** `E11_B_hard_negative_200` (`95758a87106d2af633431b7e77e83540dc1d5c1849d4d013432f74ca80894583`)  
**Dataset:** `backend/data/sushi_v9_hard_negative_curated/` (`3,231` train / `549` valid / `484` test_internal / `6` dev / `15` hist HN / `6` fresh HN)

## 1. Acquisition & Dataset Summary
- **Public API images downloaded:** `29` (`12` accepted real photos -> `6` dev + `6` fresh test; `17` cartoons/wrong-class rejected).
- **Synthetic hard negatives generated & accepted:** `210` (`35` per category across `uni`, `ikura`, `shiroebi`, `kobashira`, `marinated_squid`, `spicy_shrimp`; E10 difficulty: `20` Extreme, `30` Hard, `47` Moderate, `113` Easy).
- **Leakage Audit:** `PASS` (`0` overlap).

## 2. Comparative Evaluation (`E9-D` vs `E10` vs `E11-Control` vs `E11-B`)
- **Validation (`549` imgs):** `E9-D` `93.63%` | `E10` `93.58%` | `E11-Control` `92.76%` | `E11-B` `92.68%` (`gunkan_nori` AP50: `96.82%`, Recall: `87.89%`).
- **Internal Test (`484` imgs, 20 cls):** `E9-D` `97.00%` | `E10` `96.95%` | `E11-Control` `97.12%` | `E11-B` `96.83%` (F1 `94.55%`, Precision `95.15%`, Recall `93.96%`).
- **Hard Negative Rejection (`conf >= 0.25`):**
  - `hard_negative_dev` (`6`): `E10` `1/6` -> `E11-B` **`0/6` (`100%` rejection)**
  - `test_hard_negative_historical` (`15`): `E10` `6/15` -> `E11-B` `6/15` (`40%` FPR)
  - `test_hard_negative_fresh` (`6`): `E10` `3/6` -> `E11-B` `3/6` (`50%` FPR)
- **Canonical Anchor Check (`5` inst):** `E9-D` `0/5` | `E10` `5/5` | `E11-B` `5/5`.

## 3. Deliverables
- [`01_e11_preflight_report.md`](01_e11_preflight_report.md) .. [`13_independent_reaudit_report.md`](13_independent_reaudit_report.md)
- [`E11_QUALITY_GATE.md`](E11_QUALITY_GATE.md) (`QG-01`..`QG-65`)
- [`PHASE_02_HANDOVER_UPDATED.md`](PHASE_02_HANDOVER_UPDATED.md)

