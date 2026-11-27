# Model Selection Decision (`E9-D` vs `E10`)

**Status:** `AWAITING_APPROVAL_D`

- **`E10_gunkan_nori_expansion` Strengths:** Higher validation F1 (`91.18%` vs `90.59%`), higher validation mAP50-95 (`76.99%` vs `76.65%`), higher `test_internal` F1 (`94.76%` vs `93.18%`, `+2.80%` precision), and `5/5` detection on canonical empty `gunkan_nori` vs `0/5` for `E9-D`.
- **`E10_gunkan_nori_expansion` Trade-Offs:** `6/15` false positives on out-of-distribution CC topped gunkans (`uni`/`ikura`/`siroebi` without Unified21 topping classes), `-0.05%` mAP50 on `valid` (`93.58%` vs `93.63%`), and real independent `gunkan_nori` test set remains `BLOCKED`.
- **Rollback:** `E9_D_synthetic_expansion` (`fbf41cd...d615e8`) remains preserved and untouched.

