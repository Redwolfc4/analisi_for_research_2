# Phase 1 vs. Phase 1.1 — Before & After Comparison

| Dimension | Phase 1 (Baseline) | Phase 1.1 (Remediated) |
|---|---|---|
| Active Model Default (`config.py`) | `E8_unified_21class_v7` with E8–E2 fallback | `E9_D_synthetic_expansion` with `SUSHI_MODEL_LOCK_MODE=strict` |
| `/api/v1/model/info` Metadata | Heuristic `if "e9_" in path_lower` returning E9-D | Exact SHA-256 lookup in `model_registry.json` |
| Class Count Reporting | `21` classes without `test_internal` support caveat | `model_output_classes: 21`, `evaluated_classes: 20`, `gunkan_nori: NOT_EVALUABLE_NO_GROUND_TRUTH` |
| `iou_thresh` API Parameter | Accepted by router, ignored in `yolo_service.predict` | Propagated to `self.model.predict(..., iou=iou_thresh)` |
| Human Annotation Audit | 14+5 corrections applied without review package | 19-case contact sheet & `PENDING_HUMAN_REVIEW` CSV package |
| Reproducibility Configs | Absolute paths / temporary YAML | Portable relative YAMLs + `scientific_lock_manifest_v2.json` |
| Real External `gunkan_nori` Test Set | Missing | Formally audited and documented as `BLOCKED` |

