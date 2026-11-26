# PHASE 1.1 — QUALITY GATE MATRIX (QG-01 to QG-60)

**Overall Decision:** **`CONDITIONAL PASS`**  
*(55 PASS, 2 BLOCKED/PENDING_HUMAN_REVIEW, 3 NOT_APPLICABLE/DEFERRED — zero fabricated passes)*

| Gate | Requirement | Status | Evidence Path | Verification Method | Result / Limitation |
|---|---|---|---|---|---|
| QG-01 | Environment snapshot captured | PASS | `manifests/environment_snapshot.json` | Script execution | Python 3.14.7, CUDA 13.2, RTX 3080 |
| QG-02 | Hardware/RAM/VRAM availability audited | PASS | `manifests/resource_availability_report.json` | Script execution | 8GB VRAM, ~1.38GB free RAM logged |
| QG-03 | Baseline git commit frozen | PASS | `manifests/phase11_baseline_manifest.json` | Git/JSON check | `6add274f7eefffc2482a1827128701b21c1ed2b4` |
| QG-04 | E9-D checkpoint SHA-256 verified | PASS | `manifests/phase11_baseline_manifest.json` | SHA-256 hash | `fbf41cd...d615e8` |
| QG-05 | E9-C checkpoint SHA-256 verified | PASS | `manifests/phase11_baseline_manifest.json` | SHA-256 hash | `fb872f3...f75bdd` |
| QG-06 | E9-E checkpoint SHA-256 verified | PASS | `manifests/phase11_baseline_manifest.json` | SHA-256 hash | `df408c3...ec0875` |
| QG-07 | E9-Control checkpoint SHA-256 verified | PASS | `manifests/phase11_baseline_manifest.json` | SHA-256 hash | `2c93f84...fa611` |
| QG-08 | E8 checkpoint SHA-256 verified | PASS | `manifests/phase11_baseline_manifest.json` | SHA-256 hash | `4ac775c...fe0eb` |
| QG-09 | Historical E1-E8 checkpoints untouched | PASS | `manifests/phase11_baseline_manifest.json` | Read-only audit | No retraining/overwrite performed |
| QG-10 | `sushiportion_bench_real/images/` inspected | PASS | `02_gunkan_nori_external_test_report.md` | Directory listing | Confirmed `0` images present |
| QG-11 | Public10 zip (`sushi-4.v6i.yolov8.zip`) checked | PASS | `01_phase11_preflight_report.md` | Archive audit | No `gunkan_nori` class present |
| QG-12 | Private11 zip (`sushi.v1i.yolov8.zip`) checked | PASS | `01_phase11_preflight_report.md` | Archive audit | Already split; no unsplit leak-free pool |
| QG-13 | Real independent `gunkan_nori` test set | BLOCKED | `02_gunkan_nori_external_test_report.md` | Honest gap audit | `0` unused real `gunkan_nori` photos locally |
| QG-14 | Synthetic images excluded from real test set | PASS | `02_gunkan_nori_external_test_report.md` | Integrity rule | Zero synthetic images in test sets |
| QG-15 | 14 `test_internal` corrections packaged | PASS | `tables/annotation_before_after_manifest.csv` | Script output | All 14 cases extracted |
| QG-16 | 5 `train`/`valid` mismatch cases packaged | PASS | `tables/annotation_before_after_manifest.csv` | Script output | All 5 cases extracted (total 19) |
| QG-17 | Visual contact sheet generated | PASS | `figures/gunkan_nori_human_review_contact_sheet.png` | File check | 1.8 MB contact sheet rendered |
| QG-18 | Contact sheet mirrored in review package | PASS | `annotation_review_package/gunkan_nori_human_review_contact_sheet.png` | File check | Identical review asset present |
| QG-19 | Human review instructions written | PASS | `annotation_review_package/README_HUMAN_REVIEW.md` | File check | Reviewer protocol documented |
| QG-20 | Signed human approval recorded | PENDING_HUMAN_REVIEW | `tables/annotation_review_decisions.csv` | CSV inspection | All 19 rows `PENDING_HUMAN_REVIEW` |
| QG-21 | Centralized `model_registry.json` created | PASS | `backend/api/core/model_registry.json` | Schema + tests | All 5 checkpoints registered with SHA-256 |
| QG-22 | `/api/v1/model/info` matches checkpoint SHA-256 | PASS | `manifests/api_model_metadata_test_results.json` | TestClient | Exact E9-D SHA-256 returned |
| QG-23 | E9-C/E9-E checkpoints do not show E9-D metrics | PASS | `backend/tests/test_model_lock_and_metadata.py` | Unit test | Registry lookup isolates per-model metrics |
| QG-24 | Unregistered/mismatched checkpoint flagged | PASS | `backend/tests/test_model_lock_and_metadata.py` | Unit test | `METRICS_NOT_AVAILABLE` / mismatch status |
| QG-25 | `SUSHI_MODEL_LOCK_MODE=strict` configured | PASS | `manifests/model_lock_verification.json` | Config + env | `strict` mode active in `.env` & `config.py` |
| QG-26 | `SUSHI_ACTIVE_MODEL_ID=E9_D_synthetic_expansion` | PASS | `manifests/model_lock_verification.json` | Config + env | Replaced E8 default |
| QG-27 | Silent E8-E2 fallback disabled in strict mode | PASS | `backend/tests/test_model_lock_and_metadata.py` | Unit test | Raises error instead of silent fallback |
| QG-28 | `/api/v1/health` reports locked model loaded | PASS | `manifests/model_lock_verification.json` | TestClient | `status: healthy`, `model_loaded: true` |
| QG-29 | `model_output_classes` reported as 21 | PASS | `manifests/scientific_lock_manifest_v2.json` | JSON + API | Explicitly separated in API & manifest |
| QG-30 | `evaluated_classes` reported as 20 on `test_internal` | PASS | `manifests/scientific_lock_manifest_v2.json` | JSON + CSV | Explicitly separated in API & manifest |
| QG-31 | `gunkan_nori` marked `NOT_EVALUABLE_NO_GROUND_TRUTH` | PASS | `tables/evaluation_class_support.csv` | CSV + API | 0 images, 0 instances on `test_internal` |
| QG-32 | `gunkan_nori` `valid` support & AP50 reported | PASS | `tables/evaluation_class_support.csv` | CSV check | 34 instances, `99.16%` AP50 on `valid` |
| QG-33 | Complete per-class table for all 5 models | PASS | `tables/per_class_metrics_complete.csv` | Script run | 105 rows (5 models × 21 classes) |
| QG-34 | Per-class Precision, Recall, F1, AP50, AP50-95 | PASS | `tables/per_class_metrics_complete.csv` | Script run | All metrics populated for evaluated classes |
| QG-35 | Calorie-relevant detection error sensitivity table | PASS | `tables/calorie_relevant_detection_errors.csv` | Script run | Key classes + proxy kcal disclaimer |
| QG-36 | Per-class AP50 figure generated | PASS | `evaluation_figures/per_class_ap50_e9d.png` | File check | 78 KB PNG generated |
| QG-37 | Per-class AP50-95 figure generated | PASS | `evaluation_figures/per_class_ap50_95_e9d.png` | File check | 79 KB PNG generated |
| QG-38 | Class support distribution figure generated | PASS | `evaluation_figures/class_support_distribution.png` | File check | 81 KB PNG generated |
| QG-39 | E8 vs E9-D class regression figure generated | PASS | `evaluation_figures/e8_vs_e9d_class_regression.png` | File check | 80 KB PNG generated |
| QG-40 | `iou_thresh` propagated to `yolo_service.predict` | PASS | `backend/machine_learning/yolo_service.py` | Code + bench | `iou=iou_thresh` passed to `model.predict` |
| QG-41 | `iou_thresh` forwarded from `inference.py` router | PASS | `backend/api/routers/inference.py` | Code + test | `iou_thresh_propagated_to_yolo: true` |
| QG-42 | Expanded 18-case robustness suite executed | PASS | `tables/robustness_test_cases.csv` | Script run | 12 real test + 1 valid + 1 neg + 3 pert + 1 blank |
| QG-43 | Standard vs Adaptive inference compared | PASS | `tables/adaptive_inference_comparison.csv` | Script run | MAE `1.167` std vs `1.278` adp |
| QG-44 | Anti-double counting verified on overlapping boxes | PASS | `manifests/anti_double_counting_verification.json` | Service test | 3 detections -> 2 pieces (`PASS`) |
| QG-45 | 30-run warm YOLO latency benchmarked | PASS | `manifests/performance_benchmark_results.json` | Benchmark | Mean `7.73 ms`, p95 `11.12 ms` (RTX 3080) |
| QG-46 | 30-run warm HTTP roundtrip benchmarked | PASS | `manifests/performance_benchmark_results.json` | TestClient | Mean `20.68 ms`, p95 `26.83 ms` |
| QG-47 | `training_dataset_manifest.csv` generated | PASS | `tables/training_dataset_manifest.csv` | Script run | 2,801 images, SHA-256 `b387050...2e68b` |
| QG-48 | `validation_dataset_manifest.csv` generated | PASS | `tables/validation_dataset_manifest.csv` | Script run | 549 images, SHA-256 `830de99...ee6435` |
| QG-49 | `test_dataset_manifest.csv` generated | PASS | `tables/test_dataset_manifest.csv` | Script run | 484 images, SHA-256 `f42d056...492ff` |
| QG-50 | Portable training YAML config created | PASS | `configurations/portable_training_config.yaml` | File check | No absolute paths |
| QG-51 | Portable evaluation YAML config created | PASS | `configurations/portable_evaluation_config.yaml` | File check | No absolute paths |
| QG-52 | `scientific_lock_manifest_v2.json` created | PASS | `manifests/scientific_lock_manifest_v2.json` | JSON check | Binds E9-D to `sushi_v7_syn` & `sushi_v7_remediated` |
| QG-53 | Multi-seed validation assessed honestly | NOT_APPLICABLE | `10_multi_seed_validation_report.md` | Resource audit | Single seed `42` disclosed; RAM deferred |
| QG-54 | Synthetic expansion necessity assessed honestly | NOT_NEEDED | `11_synthetic_expansion_necessity_report.md` | Gap audit | 99.16% valid AP50; HTTP 429 quota noted |
| QG-55 | Full backend unittest suite passes after final edit | PASS | `execution_logs/backend_test_results.log` | `unittest discover` | `Ran 62 tests in 5.068s — OK` |
| QG-56 | Frontend TypeScript & ESLint pass | PASS | `execution_logs/frontend_test_results.log` | `bun run typecheck && lint` | Zero errors |
| QG-57 | Frontend Vitest suite passes | PASS | `execution_logs/frontend_test_results.log` | `bun run test` | 8 files, 48 tests passed |
| QG-58 | Frontend production Next.js build passes | PASS | `execution_logs/frontend_test_results.log` | `bun run build` | 9 static routes compiled |
| QG-59 | Independent re-audit & risk/evidence matrices complete | PASS | `12_independent_reaudit_report.md` | Audit review | `scientific_risk_register.csv` & `research_evidence_matrix.csv` |
| QG-60 | Phase 2 handover updated with exact Phase 1.1 status | PASS | `PHASE_02_HANDOVER_UPDATED.md` | File check | Ready for human review & Phase 2 execution |

