# Task 13 — Independent Re-Audit & Scientific Closure Report

**Final Scientific Decision:** **`CONDITIONAL PASS`**  
**Active Locked Model:** `E11_B_hard_negative_200` (`95758a87106d2af633431b7e77e83540dc1d5c1849d4d013432f74ca80894583`)

## Audit Findings
1. **210 Hard Negatives Accepted (`>= 200` target met):** `PASS` (`20` Extreme / `30` Hard / `47` Moderate / `113` Easy).
2. **Real Evaluation Isolation & Leakage Audit:** `PASS` (`0` synthetic images in `valid`, `test_internal`, `hard_negative_dev`, `test_hard_negative_historical`, `test_hard_negative_fresh`; `0` SHA-256/`dhash` overlaps).
3. **Training & Ablation (`E11-Control` + `E11-B`):** `PASS` (`E11-B` reduced `hard_negative_dev` FP `1/6 -> 0/6`, kept `5/5` canonical empty `gunkan_nori`).
4. **Honest Limitations / Remaining Blockers:**
   - Real-world `test_hard_negative_historical` (`6/15` FP) & `test_hard_negative_fresh` (`3/6` FP) were not reduced by synthetic Img2Img hard negatives alone (synthetic-to-real domain gap).
   - Real independent positive `gunkan_nori` test set (`test_external_gunkan_nori`) remains **`BLOCKED`** (`0` real photos).
   - 19 historical annotation cases remain `PENDING_HUMAN_REVIEW`.

