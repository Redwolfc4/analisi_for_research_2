# Model Selection Decision (`E10` vs `E11-Control` vs `E11-B`)

**Recommended Decision:** **Retain `E10_gunkan_nori_expansion` as Active Locked Model** (`AWAITING_APPROVAL_D`)

- Per Task 10 Section F policy: *"Apabila E11 tidak memberikan manfaat yang memadai, pertahankan E10."*
- `E11-B` did not improve real-world `test_hard_negative_historical` (`6/15` vs `6/15`) or `test_hard_negative_fresh` (`3/6` vs `3/6`) false-positive rates, while reducing `valid mAP50` (`93.58% -> 92.68%`) and `gunkan_nori` `valid` recall (`94.12% -> 87.89%`).
- Retaining `E10` preserves higher overall `valid` F1 (`91.18%`), `test_internal` F1 (`94.76%`), and `gunkan_nori` `valid` recall (`94.12%`), while transparently documenting the out-of-taxonomy topped-gunkan limitation for Phase 2 real data collection.

