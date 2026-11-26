# Remaining Blockers & Conditions for `FULL PASS`

1. **Real Independent `gunkan_nori` Test Set (`BLOCKED`):**
   - `backend/data/sushiportion_bench_real/images/` currently contains `0` images.
   - **Action Needed:** Capture 20–50 real-world `gunkan_nori` images in a new session, label class `13`, and evaluate `E9_D_synthetic_expansion`.
2. **Human Annotation Sign-Off (`PENDING_HUMAN_REVIEW`):**
   - Inspect `annotation_review_package/gunkan_nori_human_review_contact_sheet.png` and record `APPROVED`/`REJECTED` for all 19 cases in `tables/annotation_review_decisions.csv`.
3. **Optional Multi-Seed Variance (`DEFERRED`):**
   - Single seed (`42`) is disclosed; 3-seed validation can be scheduled in Phase 2 if compute/RAM headroom allows.

