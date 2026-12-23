# Final revision completion report

> **Correction, 23 December 2026 (v2).** Visual inspection found that two public cross-split pairs at pHash 8 or below are near duplicates of the same scene, and local-feature matching linked 75 of 153 public test photographs to a training or validation photograph. The deployed model E11-B has also been retrained on v10 (F1 92.24, mAP50 96.58, mAP50-95 74.92). See `response_to_reviewer.md`.

Date: 2026-12-23. Manuscript: "YOLOv8n and Recipe Energy Estimation for Traceable Sushi Food Records" (Journal ISI).

## 1. Status per task
| Task | Status | Note |
|---|---|---|
| 1-2 Final leakage validation, model analysis | Selesai | `final_leakage_validation.md`, `final_experiment_analysis.md` |
| Multi-seed sensitivity (4 runs) | Selesai | `multi_seed_sensitivity_analysis.md` |
| 3 Visualization | Selesai | 6 figures, 3 in manuscript, 3 supplementary |
| 4-6 Manuscript text, reviewer response, reports | Selesai | |
| 7 Table and figures in manuscript | Selesai | Table 8, Figures 3, 7, 8 |
| 8 Methodology/narrative consistency | Selesai | see section 5 |
| 9 Numbering and reference audit | Selesai | see section 3 and 6 |
| 10 PDF export | **Sebagian selesai** | PDF made, but equations are not rendered correctly (renderer limit, same on the unrevised file). Marked PREVIEW. |
| 10 Zotero refresh in Word/ONLYOFFICE | **Belum dapat dilakukan** | No Word; the ONLYOFFICE GUI cannot be driven from here. No refresh was claimed or done. |
| 11 Final report | Selesai | this file |

## 2. Changes to the manuscript (cumulative)
1. 2.4.3: opening sentence corrected (augmented copies kept together; private frames split in frame-number blocks); two paragraphs on block split and content checks; paragraph on v10 partitioning (357 images, 81 source frames, 277 to 196 private frames, 3,231 to 2,874 images, 8,294 vs 9,974 boxes); paragraph on retraining setup and evaluation protocol; Figure 3 inserted.
2. 3.1.2: sensitivity paragraph (baseline under the sensitivity protocol, three-seed means and SDs, range of change, private vs public classes, gunkan_nori); Table 8, Figures 7 and 8 inserted.
3. 3.2.4: block-split sentence and gunkan_nori note; interpretation paragraph that does not claim leakage as cause (cites Table 8, Figures 7 and 8).
4. 3.2.9: first limitation (one recording, gunkan_nori, public images without gap, weak pHash); fifth limitation (three seeds, different training route).
5. Renumbering: former Tables 8-14 are now 9-15; former Figures 3-7 are now 4, 5, 6, 9, 10.
Not changed: abstract, Table 6 (95.15 / 93.96 / 94.55 / 96.83 / 76.29), Tables 7 and 9-15 values, conclusions, references.

## 3. Final numbering
Tables: 1 literature; 2 composition v9 train; 3 evaluation splits; 4 E11-B config; 5 classes and energy; 6 box-level E11-B; 7 by image source; **8 three-seed C0/C1 (new)**; 9 negative photographs; 10 count/energy agreement; 11 photograph 0344; 12 white-box; 13 black-box; 14 accuracy percentages; 15 response time.
Figures: 1 literature procedure; 2 workflow; **3 class distribution (new)**; 4 training losses; 5 PR/F1 curves (validation); 6 confusion matrix (validation); **7 C0 vs C1 per seed (new)**; **8 per-class change (new)**; 9 interface and photograph 0344; 10 detection result 0344.
Audit result: caption sequences 1-15 and 1-10 are complete and in order; every caption is referenced in the text; the 32 earlier in-text references were remapped (including "Tables 6, 10, and 14"); no reference points to a missing number. Caution: figure references were checked by script, not by reading the final layout in Word.

## 4. New tables and figures
- Table 8: mean ± SD for C0 and C1, per-seed change, mean change, range, for precision, recall, F1, mAP50, mAP50-95. Values computed from `metrics_comparison.csv` and `multi_seed_metrics.csv`.
- Figure 3: `figures/fig_class_distribution.png`. Figure 7: `fig_c0_c1_per_seed.png`. Figure 8: `fig_per_class_delta_3seeds.png`.
- Supplementary (not in the body): `fig_confusion_c0_seed42.png`, `fig_confusion_c1_seed42.png`, `fig_pr_f1_curves_seed42.png` (recomputed from saved weights; mAP50 reproduced to within 0.0002).
- The manuscript does not mention supplementary files (the sentence was removed at the author's decision). The three supplementary figures are kept in the package for use if a reviewer asks.

## 5. Consistency of numbers
Checked by script against CSVs: baseline under sensitivity protocol (95.51 / 93.99 / 94.74 / 96.86 / 76.21), C0 and C1 mean ± SD for F1, mAP50, mAP50-95, 2,874 images, 3,231 to 2,874, 8,294 vs 9,974 boxes, 357 images from 81 frames, 277 to 196 frames: all present and matching. The PDF text contains Table 8 values and Table 6 values. The 356 public images / 290 of 404 maguro boxes come from the dry run noted in `split_distribution_report.md` (not rebuilt here). The sensitivity protocol (conf 0.001, IoU 0.6, COCO-start 30-epoch recipe) differs from Table 6 and the text, caption of Table 8, and Section 2.4.3 say so.

## 6. Citations and references
52 Zotero fields: same count before and after; field codes (instrText) hash-identical; begin/end balanced (52/52); reference list paragraphs identical. No citation was converted to static text. The new text adds no new citations. Zotero refresh: not done (see Task 10).

## 7. Document appearance check
- DOCX checks done: XML parses; opened and converted by the ONLYOFFICE converter without error. Not opened in Word.
- PDF: produced by ONLYOFFICE's converter (x2t) with a corrected font setup, 35 pages (the unrevised file converts to 31 pages in the same tool). Inspected by eye: pages 9 (Figure 3), 19 (Table 8), 20 (Figures 7, 8), 12 (equations), 17 (Figure 5 page). Tables, figures, and captions render; Baloo Tamma 2 is embedded; the minus sign and symbols render.
- **Defects seen:** equations (2) and (3) are rendered incompletely (the same happens on the unrevised file, so the converter, not the edit, is the cause); page 17 is mostly blank because the next figure is kept with its caption (a similar gap exists in the unrevised file). Page breaks in Word will differ.
- Therefore the PDF is a preview. Export the final PDF from Word or ONLYOFFICE Desktop after refreshing Zotero.
- The Greek Delta is absent from Baloo Tamma 2, so Table 8 uses the word "Change" instead of the symbol.

## 8. Limitations that must still be disclosed
One recording session for all private images; the gap is in frame numbers, not seconds (video and fps unavailable); pHash is weak for consecutive frames; gunkan_nori has no test instance; public images have no capture metadata and no gap; test block is not contiguous; three seeds, no significance test; sensitivity models use a different recipe from E11-B; validation/test selection history of E10/E11 not audited; no external test set; leakage is limited, not removed.

## 9. Files
Final package: `/run/media/salahudin/New Volume/punya kholik/ubsi/journal isi/revisi_final_20261223/`
- `..._REVISED_FINAL.docx` (final manuscript); `..._REVISED_FINAL_PREVIEW_equations_not_rendered.pdf`
- `figures/`, `supplementary/`, `reports/` (copies of the reports below)
Backups (same parent folder `.../journal isi/`):
- `...Prasetyono.BACKUP_before_multiseed_revision_20261223.docx` (state after first leakage edits)
- `...Prasetyono.BACKUP_before_tables_figures_20261223.docx` (state before this round)
- `...Prasetyono.docx` (original name; contains the round-2 text edits, no table/figure additions, not renumbered)
- The very first pre-edit copy is only in the session scratchpad and may be gone.
Experiment artifacts: `/run/media/salahudin/New Volume/github/analisi_for_research_2/backend/reports/leakage_audit_20261223/` (all reports, CSVs, `figures/`, scripts, `logs/`); runs in `backend/runs/sushi_revised/` and `backend/runs/sushi_revised_seeds/`; scripts in `backend/scripts/training/`. Nothing in those folders was deleted or overwritten. JOUTICA manuscript untouched.
Build scripts for the DOCX are in the session scratchpad only (`build_final.py`); they are not saved in the repository.
