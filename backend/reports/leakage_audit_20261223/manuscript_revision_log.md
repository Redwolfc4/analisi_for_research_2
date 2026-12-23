# Manuscript revision log

File edited in place: `Sushi_AI_JournalISI_Gambar_16260012_salahudin Kholik Prasetyono.docx` (folder `.../ubsi/journal isi/`).
Backup before this revision round: same folder, `...BACKUP_before_multiseed_revision_20261223.docx`. Earlier backup (before the first leakage edits): scratchpad copy, may be cleared by reboot. The JOUTICA manuscript was not touched. Zotero fields and tables were not modified. Editing method: direct XML edit of `word/document.xml`, XML validated, atomic replace.

| # | Section | Change | Source of numbers |
|---|---|---|---|
| 1 | 2.4.3 | Earlier round: two paragraphs on block split and content checks; "split by source photograph" wording corrected | `final_leakage_validation.md` |
| 2 | 2.4.3 | New paragraph: v10 partitioning (357 images, 81 frames, 277 to 196 private frames, 3,231 to 2,874 images, 8,294 vs 9,974 boxes; public dry run 356 images / 290 of 404 maguro boxes) | `split_distribution_report.md` |
| 3 | 2.4.3 | New paragraph: C0/C1 setup, seeds, checkpoint selection, evaluation protocol, difference from Table 6, E10-init model excluded | `multi_seed_sensitivity_analysis.md`, run metadata |
| 4 | 3.1.2 | New paragraph after Table 7: baseline under sensitivity protocol, three-seed means and SDs, per-seed differences, private vs public classes, gunkan_nori | `metrics_comparison.csv`, `multi_seed_metrics.csv`, per-class CSVs |
| 5 | 3.2.4 | Earlier round: leakage sentence and gunkan_nori note. New paragraph: interpretation and limits | same |
| 6 | 3.2.9 | First limitation extended (gunkan_nori, public images without gap); fifth limitation extended (three seeds, different training route) | text |

## Not changed, and why
- Abstract, Table 6, Tables 7 to 14, and conclusions: they describe E11-B under the original protocol and were not recomputed. Numbers in Table 6 (95.15 / 93.96 / 94.55 / 96.83 / 76.29) differ slightly from the same model scored at conf 0.001 / IoU 0.6 (95.51 / 93.99 / 94.74 / 96.86 / 76.21), so no old number was replaced.
- (Superseded in round 3: Table 8 and Figures 3, 7, 8 were added and all later tables and figures renumbered; see FINAL_REVISION_COMPLETION_REPORT.md.)
- The abstract does not mention the sensitivity analysis. Consider one sentence if the word limit allows.
- The PDF next to the docx is stale; re-export it. Refresh the Zotero fields in the editor.

## Known inconsistencies to check by hand
- (Resolved in round 3: the 2.4.3 opening sentence now says augmented copies were kept together and that private frames were split in frame-number blocks.)
- The abstract and Table 2 describe the v9 training set (3,231 images); v10 appears only as a sensitivity variant.
- Phrase "we cannot rule out that some come from the same visit" for public images remains valid.

## Round 3 (tables, figures, renumbering)
File: revisi_final_20261223/...REVISED_FINAL.docx. Built from the round-2 DOCX (backup: ...BACKUP_before_tables_figures_20261223.docx). Added Table 8 (3-seed comparison), Figures 3, 7, 8; renumbered former Tables 8-14 to 9-15 and former Figures 3-7 to 4-6, 9, 10 in captions and in all 32 in-text references; corrected the 2.4.3 opening sentence; added pHash limitation to 3.2.9. Zotero field text (instrText) and the reference list are byte-identical to the previous version; abstract unchanged.

## Round 4: v2 (23 December 2026)
File: `..._REVISED_FINAL_v2.docx`, built by `manuscript_v2_build/edit_v3.py` from `..._REVISED_FINAL.docx`, which was not changed. Covers the 17 comments (`response_to_17_comments.md`) and the leakage additions: abstract sentence, corrected public-pair statement, E11-B retrained on v10 in Table 6. Table and figure numbers are unchanged. References [21] and [22] were replaced in the text and in the embedded Zotero data; both items must also be added to the Zotero library before a refresh.
Frontend: upload limit changed from 15 MB to 10 MB in five files to match the backend.
