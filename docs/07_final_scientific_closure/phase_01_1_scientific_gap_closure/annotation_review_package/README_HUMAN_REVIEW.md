# Human Annotation Review Package — Instructions

**Status:** `PENDING_HUMAN_REVIEW`  
**Target Cases:** 14 `test_internal` (`gunkan_nori` -> `tobiko_gunkan`) + 5 `train`/`valid` mismatch cases.

## How to Complete Review

1. Open [`gunkan_nori_human_review_contact_sheet.png`](gunkan_nori_human_review_contact_sheet.png) (also mirrored in `../figures/gunkan_nori_human_review_contact_sheet.png`).
2. Inspect each cropped bounding box and compare the visual topping against `gunkan_nori` (empty nori cup / plain seaweed wrap) vs. `tobiko_gunkan` (orange/red fish roe topping).
3. Open [`../tables/annotation_review_decisions.csv`](../tables/annotation_review_decisions.csv) and update `review_status` from `PENDING_HUMAN_REVIEW` to `APPROVED` or `REJECTED`, filling in `reviewer_name`, `review_date`, and `notes`.
4. Do not mark Phase 1.1 annotation audit as `FULL PASS` until all 19 rows have signed human decisions.

