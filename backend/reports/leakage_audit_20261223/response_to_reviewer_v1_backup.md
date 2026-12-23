# Response to reviewer: data leakage

**Reviewer comment.** Data-leakage check. The private images come from video frames of one recording session, so similar frames may fall into both training and test data. The dataset should be re-split by video segment or time range.

We thank the reviewer. The concern is valid, and we checked it directly. Below we state what the existing split already did, what we changed, what we measured, and what remains open.

| Reviewer Comment | Action Taken | Evidence | Manuscript Section |
|---|---|---|---|
| Frames from one session may appear in both train and test. | Audited the existing split. The 386 private source frames were already assigned in contiguous frame-number blocks, not at random (validation 0-15 and 204-235, training 24-195, 244-323 and 456-490, test 344-435). We had described this wrongly as a split by source photograph; the text now states the real rule. | No frame number is in two splits. Closest cross-split distances were 9 (train-valid), 21 (train-test), 109 (valid-test) frames. `final_leakage_validation.md` | 2.4.3, 3.2.4 |
| Re-split by video segment or time range. | Built a stricter split (v10): training frames within 30 frame numbers of any validation or test frame were removed with their augmented copies (357 images, 81 source frames; private training frames 277 to 196). Validation and test files were kept byte-identical so results stay comparable. | Closest cross-split distance is now 30 frames. Train 3,231 to 2,874 images. `split_distribution_report.md`, `final_leakage_validation.md` | 2.4.3 |
| Are duplicate or near-duplicate images shared across splits? | SHA-256 and perceptual-hash checks over 4,291 images. | 0 identical files across splits. Private pHash minimum distance 10, none at 8 or below; public minimum 8. Public-private overlap: 0 identical files, minimum distance 10. The check is weak for consecutive video frames (median distance 28 between neighbors), so it supports but does not prove independence. | 2.4.3 |
| Does the reported performance depend on the leaky split? | Retrained C0 (v9) and C1 (v10) from the same COCO checkpoint with the same recipe, three seeds each, and scored both on the identical test images. | mAP50-95: C0 76.93 ± 0.48, C1 74.91 ± 0.31; mAP50: 97.23 ± 0.22 vs 96.42 ± 0.31; F1: 93.86 ± 0.72 vs 92.09 ± 0.84 (mean ± SD, 3 seeds). C1 was lower in every seed (mAP50-95 by 1.61 to 2.58 points). No significance test is reported. `multi_seed_sensitivity_analysis.md` | 2.4.3, 3.1.2, 3.2.4 |

## What this does and does not show
- The drop is consistent in direction and about two points in mAP50-95. It is larger for private classes (3.6 points on average) than public classes (0.4 points). This fits some help from neighboring frames in the original split, but it does not prove leakage was the cause: removing 357 training images also changes class balance, and two public classes with unchanged training images also fell.
- **We do not claim that leakage is eliminated.** All private images, including test, still come from one recording. A frame gap limits similarity between neighbors but cannot show independence between sessions, venues, or cameras. The manuscript now says so in Sections 3.2.4 and 3.2.9. The remedy the reviewer's logic points to, an external test set from other sessions or restaurants, is listed as future work.
- Frame numbers are not time. The video and its frame rate were not available, so "30 frames" cannot be converted to seconds.
- The test block contains no gunkan_nori, so that class cannot be evaluated.
- Public images carry no capture metadata and were not given a gap; a 30-number gap would have removed 356 more public images, including 290 of 404 maguro_tuna_nigiri training boxes.
- The original figures in Table 6 and the application results (Tables 9 to 14) were not recomputed and are unchanged. They are based on the original split. The sensitivity analysis uses a different training route (COCO start, 30 epochs) and evaluation threshold (conf 0.001), so its numbers should not be compared with Table 6 directly.

## Changes in the manuscript
1. 2.4.3: two new paragraphs (v10 partitioning; retraining setup and protocol).
2. 3.1.2: one paragraph reporting the three-seed comparison.
3. 3.2.4: one paragraph interpreting it, with its limits.
4. 3.2.9: first and fifth limitations extended.
5. Earlier edits (already in the file): the block-split description in 2.4.3, the corrected sentence in 3.2.4, the first limitation.

## Addendum: where the evidence now sits in the manuscript (final numbering)
- Table 8: C0 (v9) vs C1 (v10), three seeds, mean ± SD, per-seed changes and their range (Section 3.1.2).
- Figure 3: boxes per class in each split (Section 2.4.3). Figure 7: C0 vs C1 per seed. Figure 8: per-class change in mAP50-95 (Section 3.1.2).
- Because of the new table and figures, former Tables 8 to 14 are now Tables 9 to 15, and former Figures 3 to 7 are now Figures 4 to 6, 9, and 10.
- Confusion matrices and precision-recall / F1 curves of C0 and C1 (seed 42) are kept as files and are not cited in the manuscript.
