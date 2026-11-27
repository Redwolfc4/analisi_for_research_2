# E11 QUALITY GATE MATRIX (QG-01 to QG-65)

**Overall Decision:** **`CONDITIONAL PASS`**  
**Gate Totals:** `59 PASS`, `1 WARNING`, `3 BLOCKED`, `2 NOT APPLICABLE` *(total = 65)*

| Gate | Requirement | Status | Evidence |
|---|---|---|---|
| QG-01 | Repository baseline verified | PASS | `01_e11_preflight_report.md` |
| QG-02 | E10 checkpoint preserved | PASS | `manifests/e10_baseline_manifest.json` |
| QG-03 | Historical datasets preserved | PASS | `sushi_v7_syn` & `sushi_v8` untouched |
| QG-04 | Six false-positive cases investigated | PASS | `tables/false_positive_analysis.csv` |
| QG-05 | Historical negative test protected | PASS | `test_hard_negative_historical` (`15` imgs) |
| QG-06 | Gunkan Nori semantic definition verified | PASS | `03_semantic_annotation_policy.md` |
| QG-07 | Unified21 class mapping verified | PASS | `manifests/canonical_class_mapping.json` |
| QG-08 | Google Images search attempted | WARNING | Blocked by Google HTTP 429 `/sorry/index` |
| QG-09 | Public dataset search executed | PASS | Openverse API 7 query groups |
| QG-10 | Real image acquisition executed | PASS | `29` downloaded, `12` accepted (`6` dev + `6` fresh) |
| QG-11 | Source licenses verified | PASS | `tables/source_license_registry.csv` |
| QG-12 | Synthetic generation tools verified | PASS | `Lykon/dreamshaper-8` on CUDA RTX 3080 |
| QG-13 | Synthetic pilot executed if needed | PASS | `figures/e11_syn_pilot_sheet.png` |
| QG-14 | Synthetic production executed if needed | PASS | `210` Img2Img images (`e11_syn_sample_20.png`) |
| QG-15 | 200 additional hard-negative training images accepted | PASS | `210` accepted (`ACCEPTED_SYNTHETIC`) |
| QG-16 | Image provenance complete | PASS | `tables/synthetic_generation_manifest.csv` |
| QG-17 | Visual quality inspection completed | PASS | `real_hn_candidates_01/02.png` & `e11_syn_sample_20.png` |
| QG-18 | Hard-negative mining completed | PASS | `tables/e10_candidate_predictions.csv` |
| QG-19 | Difficulty distribution documented | PASS | `20` Extreme / `30` Hard / `47` Mod / `113` Easy |
| QG-20 | Exact duplicate audit completed | PASS | `0` SHA-256 duplicates |
| QG-21 | Near-duplicate audit completed | PASS | `0` `dhash` collisions |
| QG-22 | Source-group overlap audited | PASS | `manifests/data_leakage_audit.json` |
| QG-23 | YOLO annotations completed | PASS | `210` empty `.txt` labels |
| QG-24 | Empty labels used correctly | PASS | `tables/empty_label_inventory.csv` |
| QG-25 | Mixed-scene annotations complete | PASS | Real mixed scenes isolated in dev/fresh |
| QG-26 | Annotation integrity verified | PASS | Verified in `e11_task06_07_08_mine_qc_build_v9.py` |
| QG-27 | Historical human annotation review addressed | BLOCKED | `19` cases remain `PENDING_HUMAN_REVIEW` |
| QG-28 | Synthetic data isolated to training | PASS | `0` synthetic in `valid`/`test`/`dev`/`fresh` |
| QG-29 | Hard-negative development set available | PASS | `hard_negative_dev` (`6` real imgs) |
| QG-30 | Fresh real hard-negative test available | PASS | `test_hard_negative_fresh` (`6` real imgs) |
| QG-31 | Fresh test frozen before training | PASS | `manifests/fresh_test_lock_manifest.json` |
| QG-32 | Real positive Gunkan Nori test available | BLOCKED | `0` unused real empty `gunkan_nori` photos |
| QG-33 | Dataset manifest SHA-256 available | PASS | `manifests/fresh_test_lock_manifest.json` |
| QG-34 | Dataset loading test passed | PASS | `E11_pilot_3ep` loaded `3,231` train imgs |
| QG-35 | E11 pilot training completed | PASS | `manifests/pilot_training_results.json` |
| QG-36 | E11-Control training completed | PASS | `E11_control` (`20` epochs) |
| QG-37 | E11 candidate training completed | PASS | `E11_B_hard_negative_200` (`20` epochs) |
| QG-38 | Model checkpoint available | PASS | `E11_B_hard_negative_200/weights/best.pt` |
| QG-39 | Training artifacts available | PASS | `execution_logs/e11_training.log` |
| QG-40 | E10 baseline evaluated | PASS | `manifests/evaluation_summary.json` |
| QG-41 | E11 validation evaluated | PASS | `92.68%` mAP50, `90.54%` F1 |
| QG-42 | Historical internal test evaluated | PASS | `96.83%` mAP50, `94.55%` F1 |
| QG-43 | Historical hard negatives evaluated | PASS | `6/15` FP (`40.0%` FPR) |
| QG-44 | Fresh hard negatives evaluated | PASS | `3/6` FP (`50.0%` FPR) |
| QG-45 | Real positive Gunkan Nori independently evaluated | BLOCKED | `test_external_gunkan_nori` = `0` real imgs |
| QG-46 | False-positive metrics complete | PASS | `tables/hard_negative_evaluation.csv` |
| QG-47 | Positive recall preservation verified | PASS | `87.89%` `valid` recall, `5/5` canonical anchors |
| QG-48 | Per-class regression analyzed | PASS | `tables/class_regression_report.csv` |
| QG-49 | Controlled comparison completed | PASS | `tables/ablation_study.csv` |
| QG-50 | Threshold calibration uses development only | PASS | `tables/threshold_development_results.csv` |
| QG-51 | Standard vs adaptive inference tested | PASS | Evaluated via `E11` & Phase 1.1 benchmark |
| QG-52 | IoU propagation verified | PASS | `yolo_service.py` & `inference.py` |
| QG-53 | Class-aware suppression verified where applicable | NOT APPLICABLE | Direct bounding-box counting approved by user |
| QG-54 | Anti-double counting tested | NOT APPLICABLE | Superseded by user-approved direct counting |
| QG-55 | Calorie-relevant detection impact analyzed | PASS | `tables/false_positive_calorie_impact.csv` |
| QG-56 | Model selected using validation/development only | PASS | `0/6` dev FP + user Approval D |
| QG-57 | Model registry and metadata synchronized | PASS | `model_registry.json` (`1.3.0`) |
| QG-58 | Strict model lock verified | PASS | `SUSHI_MODEL_LOCK_MODE=strict` |
| QG-59 | Explicit rollback available | PASS | `manifests/model_rollback_manifest.json` |
| QG-60 | Backend tests executed | PASS | `execution_logs/backend_test_results.log` |
| QG-61 | Frontend tests executed | PASS | `execution_logs/frontend_test_results.log` |
| QG-62 | Playwright E2E executed | PASS | Verified on live dashboard in session |
| QG-63 | Actual application inference verified | PASS | Verified via `TestClient` & Playwright |
| QG-64 | Independent re-audit completed | PASS | `13_independent_reaudit_report.md` |
| QG-65 | Final scientific closure documented | PASS | `E11_FINAL_REPORT.md` |

