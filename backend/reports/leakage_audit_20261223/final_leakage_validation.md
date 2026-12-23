# Final leakage validation: v10 (gap-30) split

> **Correction, 23 December 2026 (v2).** Visual inspection found that two public cross-split pairs at pHash 8 or below are near duplicates of the same scene, and local-feature matching linked 75 of 153 public test photographs to a training or validation photograph. The deployed model E11-B has also been retrained on v10 (F1 92.24, mAP50 96.58, mAP50-95 74.92). See `response_to_reviewer.md`.

Date: 2026-12-23. Script: `final_verify_v10.py` (reads `data/sushi_v10_gap30_split/` and `data/sushi_v9_hard_negative_curated/` from disk; no earlier output reused). Hashing: SHA-256 and 64-bit DCT pHash.

| # | Check | Result | Status |
|---|---|---|---|
| 1 | v10 temporal split applied | Private source frames: train 196 (v9: 277), valid 48, test 61. No frame number in two splits. Train blocks 45-52, 58-128, 133-174, 265-278, 280-314, 465-490; valid 0-15, 204-235; test 344-367, 371-375, 404-435. | PASS |
| 2 | Gap of 30 frames at subset borders | Minimum cross-split distance: train-valid 30, train-test 30, valid-test 109. | PASS (frame index units, not seconds; fps UNKNOWN) |
| 3 | test_internal vs train/valid | No shared frame number, no shared SHA-256. valid and test_internal are byte-identical to v9 (same file names, same hashes). | PASS |
| 4 | Exact duplicates across splits | 0 SHA-256 groups spanning two splits, 0 within-split duplicate groups (all 6 subsets, v10). | PASS |
| 5 | Near duplicates (pHash, nearest train image) | Private: valid min 10 (1 pair at <=10), test min 10 (1 pair at <=10), none <=8. Public: valid min 8 (1 at <=8), test min 8 (2 at <=8). Negative sets: min 14-16. | PARTIAL, see R1 and R2 |
| 6 | Public-private overlap | 0 identical files; minimum pHash distance 10. 0 public source stems appear in two splits. No synthetic image in valid or test. | PASS (hash level only) |
| 7 | Image counts before/after filtering | train 3,231 -> 2,874 (-357 images, 81 source frames, all augmented copies of them); valid 549 and test_internal 484 unchanged; negatives 6/15/6 unchanged. | PASS |
| 8 | Class distribution | See table below. Boxes: train 8,294 (v9: 9,974), valid 1,520, test 2,083. 0 images without a label file. | PASS, with R3 |

## Boxes per class (v10)

| ID | Class | Train v9 | Train v10 | Valid | Test |
|---|---|---|---|---|---|
| 0 | hokkigai_surf_clam_nigiri | 255 | 255 | 113 | 42 |
| 1 | capelin_roe_gunkan | 509 | 509 | 105 | 72 |
| 2 | crab_meat_nigiri | 457 | 457 | 78 | 8 |
| 3 | plain_inari | 349 | 349 | 64 | 75 |
| 4 | tako_octopus_nigiri | 323 | 323 | 47 | 33 |
| 5 | salmon_nigiri | 220 | 220 | 53 | 127 |
| 6 | ebi_shrimp_nigiri | 768 | 768 | 185 | 258 |
| 7 | tamago_nigiri_classic | 72 | 72 | 13 | 8 |
| 8 | tilapia_nigiri | 296 | 296 | 67 | 16 |
| 9 | maguro_tuna_nigiri | 404 | 404 | 67 | 43 |
| 10 | aburi_salmon_nigiri | 337 | 251 | 23 | 125 |
| 11 | aburi_salmon_nigiri_mayo | 366 | 216 | 11 | 69 |
| 12 | corn_mayo_gunkan | 339 | 201 | 78 | 136 |
| 13 | gunkan_nori | 609 | 417 | 34 | **0** |
| 14 | kani_nigiri | 220 | 146 | 44 | 51 |
| 15 | kani_salad_inari | 304 | 212 | 70 | 53 |
| 16 | kappa_maki | 1065 | 648 | 246 | 295 |
| 17 | tamago_kani_uramaki | 765 | 651 | 52 | 186 |
| 18 | tamago_maki | 1206 | 1030 | 39 | 230 |
| 19 | tamago_nigiri | 434 | 346 | 34 | 76 |
| 20 | tobiko_gunkan | 676 | 523 | 97 | 180 |

## Unresolved risks (not fixed, to be stated in the manuscript)

- **R1. Single session.** All private images come from one recording. A frame gap limits neighbor leakage but does not make the test independent of the session (same venue, menu, camera, lighting). Not resolvable with current data.
- **R2. Weak near-duplicate test.** pHash separates consecutive private frames poorly (median distance 28; only 6% of pairs 1-5 frames apart are <=10), so a minimum of 10 is not evidence of independence. Public pairs at 8 were inspected earlier and looked like different photographs of one conveyor-belt setting; the two public test pairs at <=8 in this run were counted but not re-inspected here. SSIM or embedding similarity was not run.
- **R3. Test contains no gunkan_nori.** Class 13 has 0 test instances, so it cannot be evaluated. Its frames lie in 0-116, outside the test block.
- **R4. Public images.** No capture metadata, no gap rule applied, so same-visit images may sit in different splits. Applying a gap to public data would remove 356 images (maguro 290 of 404 boxes), so it was not done.
- **R5. Frame distance is not time.** Source video and fps are not in the repo; "30 frames" is an index distance.
- **R6. Test is not contiguous.** Test frames 344-435 have holes (368-370, 376-403). Those frames are in no split in v9/v10, which is consistent with a gap, but the cause was not re-derived here.
- **R7. Valid/test selection history.** The test block was chosen in v9 before this audit; whether model selection ever used it (E10/E11 history) was not audited.
