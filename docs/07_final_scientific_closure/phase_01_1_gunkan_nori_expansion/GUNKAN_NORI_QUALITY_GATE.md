# GUNKAN NORI EXPANSION — QUALITY GATE MATRIX (QG-01 to QG-50)

**Overall Scientific Decision:** **`CONDITIONAL PASS`**  
*(46 PASS, 1 WARNING, 3 BLOCKED — zero fabricated passes)*

| Gate | Quality Gate | Status | Evidence / Result |
|---|---|---|---|
| QG-01 | Repository baseline verified | PASS | `baseline_manifest.json`, `01_preflight_report.md` |
| QG-02 | Historical artifacts preserved | PASS | E1–E9 & `sushi_v7_syn` untouched |
| QG-03 | Gunkan Nori semantic definition approved | PASS | Approval A locked Canonical Empty Gunkan Base (`02_gunkan_nori_semantic_definition.md`) |
| QG-04 | Google Images search executed | WARNING | Blocked by Google HTTP 429 `/sorry/index` anti-bot gate (not bypassed) |
| QG-05 | Public dataset search executed | PASS | Openverse, Wikimedia Commons, Roboflow, Kaggle, GitHub searched (`159` API candidates) |
| QG-06 | Original image sources traced | PASS | `tables/real_image_sources.csv` |
| QG-07 | Real image licenses verified | PASS | `tables/source_license_registry.csv` (`CC0`, `CC BY`, `CC BY-SA`) |
| QG-08 | Real image acquisition executed | PASS | `16` downloaded (`15` accepted real hard negatives, `1` rejected) |
| QG-09 | Synthetic generator availability verified | PASS | Antigravity `image-generator` (`3` imgs -> HTTP 429) -> local `Lykon/dreamshaper-8` on RTX 3080 |
| QG-10 | Synthetic pilot executed if required | PASS | `12` text2img failed semantic check -> `6` Img2Img pilot passed (`synthetic_pilot_img2img_sheet.png`) |
| QG-11 | Synthetic production executed if required | PASS | `220` clean Img2Img images generated (`syn_clean_sample_20.png`) |
| QG-12 | 200 additional training images accepted | PASS | `220` accepted (`target_200_met: true`) |
| QG-13 | Image quality control completed | PASS | `tables/image_quality_gate.csv` |
| QG-14 | Semantic consistency verified | PASS | Visually verified on `syn_clean_sample_20.png` |
| QG-15 | Exact duplicate audit completed | PASS | `0` SHA-256 duplicates |
| QG-16 | Near-duplicate audit completed | PASS | `0` perceptual `dhash` collisions |
| QG-17 | Source-group overlap audited | PASS | `manifests/data_leakage_audit.json` |
| QG-18 | YOLO annotations completed | PASS | `220/220` `.txt` label files (`13 xc yc w h`) |
| QG-19 | Annotation integrity verified | PASS | `tables/annotation_quality_gate.csv` |
| QG-20 | All 21 class mappings consistent | PASS | `backend/data/sushi_v8_gunkan_nori_expanded/data.yaml` |
| QG-21 | Synthetic data isolated to train | PASS | `synthetic_in_valid: 0`, `synthetic_in_test_internal: 0` |
| QG-22 | Real independent validation data available | BLOCKED | `0` real empty `gunkan_nori` images found; historical `valid` (`34` inst) preserved |
| QG-23 | Real independent test data available | BLOCKED | `test_external_gunkan_nori` has `0` real empty `gunkan_nori` photos |
| QG-24 | Independent test set frozen | BLOCKED | Marked `BLOCKED` (`README_BLOCKED.md`), no synthetic substitution |
| QG-25 | Dataset manifest SHA-256 available | PASS | `manifests/final_dataset_expansion_summary.json` |
| QG-26 | Dataset loading test passed | PASS | Loaded in `train_e10_gunkan_nori.py` |
| QG-27 | E10 pilot training executed | PASS | `E10_pilot_3ep` (`3` epochs, 0 NaNs) |
| QG-28 | E10 full training executed | PASS | `E10_gunkan_nori_expansion` (`30` epochs, RTX 3080) |
| QG-29 | E10 checkpoint available | PASS | `backend/runs/sushi/E10_gunkan_nori_expansion/weights/best.pt` (`c581bfb...4202`) |
| QG-30 | Training logs and metrics available | PASS | `execution_logs/e10_training.log`, `manifests/checkpoint_manifest.json` |
| QG-31 | E9-D baseline evaluated | PASS | `manifests/evaluation_summary.json` |
| QG-32 | E10 validation evaluated | PASS | Precision `86.88%`, Recall `95.92%`, F1 `91.18%`, mAP50 `93.58%`, mAP50-95 `76.99%` |
| QG-33 | Historical internal benchmark evaluated | PASS | Precision `94.79%`, Recall `94.72%`, F1 `94.76%`, mAP50 `96.95%`, mAP50-95 `76.38%` |
| QG-34 | Real independent Gunkan Nori test executed | BLOCKED | `test_external_gunkan_nori` = `0` real images (`BLOCKED`); canonical anchor check `5/5` vs `0/5` |
| QG-35 | Per-class metrics completed | PASS | `tables/per_class_metrics.csv` |
| QG-36 | Gunkan Nori confusion analyzed | PASS | `6/15` out-of-dist topped-gunkan FPs documented in `10_robustness_testing_report.md` |
| QG-37 | E9-D vs E10 comparison completed | PASS | `tables/e9_vs_e10_comparison.csv`, `evaluation_figures/e9d_vs_e10_comparison.png` |
| QG-38 | Class regression analyzed | PASS | `tables/class_regression_report.csv` |
| QG-39 | Robustness testing completed | PASS | `tables/robustness_test_cases.csv` |
| QG-40 | Anti-double counting verified | PASS | `manifests/anti_double_counting_results.json` (`3` -> `2`, `PASS`) |
| QG-41 | Model selection based on validation | PASS | Approval D selected `E10_gunkan_nori_expansion` (`model_selection_decision.md`) |
| QG-42 | Final model integration verified | PASS | `model_registry.json` (`1.2.0`) & `backend/.env` |
| QG-43 | Application regression tests executed | PASS | `execution_logs/backend_regression.log` (`62/62`) & `frontend_regression.log` (`48/48` + `next build`) |
| QG-44 | Scientific lock updated | PASS | `manifests/scientific_lock_manifest_updated.json` |
| QG-45 | Rollback mechanism available | PASS | `manifests/model_rollback_manifest.json` (`E9_D_synthetic_expansion`) |
| QG-46 | No fabricated scientific evidence | PASS | All limitations & `BLOCKED` gates disclosed |
| QG-47 | No synthetic data in real test | PASS | `0` synthetic images in `valid`, `test_internal`, or `test_external_gunkan_nori` |
| QG-48 | Independent re-audit completed | PASS | `12_independent_reaudit_report.md` |
| QG-49 | Remaining limitations documented | PASS | Synthetic domain gap + `BLOCKED` external real test + single seed `42` |
| QG-50 | Final scientific closure completed | PASS | `GUNKAN_NORI_FINAL_REPORT.md` |

