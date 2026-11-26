# Task 1.1.11 — Independent Re-Audit Report

**Overall Scientific Decision:** **`CONDITIONAL PASS`**  
**Audit Date:** 2026-11-26  
**Selected Locked Model:** `E9_D_synthetic_expansion` (`fbf41cd7a560b19ac44d125aebac0fc7581bb882e4c33ae92b7cd0acf6d615e8`)

---

## 1. Re-Audit Summary

Every technical gap identified after Phase 1 was independently verified against executable tests, API responses, SHA-256 manifests, and per-class evaluation tables:

- **Resolved (`PASS`):**
  - Checkpoint-specific API metadata (`model_registry.json` + SHA-256 verification).
  - Strict scientific model lock (`SUSHI_MODEL_LOCK_MODE=strict`, no silent E8–E2 fallback).
  - Explicit separation of `model_output_classes` (`21`) vs. `evaluated_classes` (`20`) with `gunkan_nori` marked `NOT_EVALUABLE_NO_GROUND_TRUTH` on `test_internal`.
  - Complete per-class metrics (`precision`, `recall`, `F1`, `AP50`, `AP50-95`, support) + calorie-relevant error table + 4 evaluation figures.
  - `iou_thresh` propagation fix in `yolo_service.py` & `inference.py`, 18-case expanded robustness suite, anti-double counting check, and 30-run warm benchmark (`7.73 ms` YOLO / `20.68 ms` HTTP).
  - Full backend (`62/62` unittest OK) and frontend (`typecheck`, `lint`, `48/48` vitest, `next build`) regression passes.
  - Reproducibility manifests (`v2.0.0-phase1.1`) and portable YAML configs.
- **Open / Conditionally Gated (`BLOCKED` / `PENDING_HUMAN_REVIEW` / `DEFERRED`):**
  - **Real independent `gunkan_nori` test set (`BLOCKED`):** `0` unused real `gunkan_nori` images available locally.
  - **Human annotation review (`PENDING_HUMAN_REVIEW`):** 19-case review package generated; awaiting human visual sign-off in `tables/annotation_review_decisions.csv`.
  - **Multi-seed validation (`NOT_APPLICABLE / RESOURCE_DEFERRED`):** single seed `42` only.

## 2. Supporting Audit Tables

- [`tables/scientific_risk_register.csv`](tables/scientific_risk_register.csv)
- [`tables/research_evidence_matrix.csv`](tables/research_evidence_matrix.csv)
- [`before_after_comparison.md`](before_after_comparison.md)
- [`remaining_blockers.md`](remaining_blockers.md)

