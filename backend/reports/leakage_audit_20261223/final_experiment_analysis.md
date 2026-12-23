# Final experiment analysis

Source: `metrics_comparison.csv`, `per_class_metrics.csv`. All models evaluated on the same `test_internal` (484 images, 2,083 instances, 20 classes with instances) at conf 0.001, IoU 0.6, imgsz 640. Single seed (42) per experiment. No confidence intervals.

| Model | Init, data, epochs | P | R | F1 | mAP50 | mAP50-95 |
|---|---|---|---|---|---|---|
| A. E11-B baseline | E10 -> E11-B chain, v9 | 0.9551 | 0.9399 | 0.9474 | 0.9686 | 0.7621 |
| B1 | E10 best.pt, v10, 20 ep | 0.9476 | 0.9424 | 0.9450 | 0.9657 | 0.7574 |
| C0 | yolov8n.pt, v9, 30 ep | 0.9246 | 0.9385 | 0.9315 | 0.9715 | 0.7650 |
| C1 | yolov8n.pt, v10, 30 ep | 0.9178 | 0.9388 | 0.9282 | 0.9666 | 0.7462 |

C1 - C0: P -0.0068, R +0.0003, F1 -0.0033, mAP50 -0.0049, mAP50-95 -0.0188.

## Reading
- **Valid comparison is C0 vs C1** (same recipe, only train data differs). The change is small and in one direction on mAP, but with one seed it cannot be called significant.
- **A is not comparable to C0/C1 as a recipe**: E11-B used a two-stage chain with different epochs. C0 exceeds A by +0.0029 in both mAP50 and mAP50-95 while P is 0.031 lower, so recipe differences move the metrics by amounts comparable to the C0-C1 effect on mAP50.
- **B1 is contaminated**: E10 was trained on the v9 split and saw frames that v10 removed. Report as supplementary only.
- **Protocol**: baseline re-evaluated here gives mAP50 96.86 / mAP50-95 76.21 vs 96.83 / 76.29 in the manuscript. Manuscript numbers stay; the sensitivity table must say its protocol.

## Per-class C0 -> C1 (ap50-95 on test)
20 classes: 13 down, 7 up; mean change -0.0188 (equals the overall mAP50-95 change). Classes 0-9 are public and have identical training data in C0 and C1, so their changes measure run-to-run noise: mean -0.010 over 10 classes, +0.000 over 9 excluding tamago_nigiri_classic (n=8, -0.103), range -0.032 to +0.021. Private classes 10-20 (excluding gunkan_nori) changed -0.028 on average, with 8 of 10 down. This pattern is consistent with a small leakage effect on private frames, but the noise range of public classes (up to 0.03, 0.10 at n=8) overlaps most private changes, so per-class claims are not supported.
- Largest private drops: tamago_nigiri -0.068 (n=76), tamago_maki -0.059 (n=230), kani_salad_inari -0.057 (n=53), tamago_kani_uramaki -0.046 (n=186). Gain: aburi_salmon_nigiri +0.063 (n=125).
- Classes with n<=16 (crab_meat_nigiri 8, tamago_nigiri_classic 8, tilapia_nigiri 16): not interpreted.
- **gunkan_nori: 0 test instances, not evaluable.**

## Recommendation
1. Describe v10 as a sensitivity analysis: widening the gap lowered mAP50-95 by 1.9 points and mAP50 by 0.5 points in a single-seed comparison.
2. Do not claim leakage was removed; claim it was limited, and keep R1-R5 in limitations.
3. Optional, needs your approval: 2 more seeds for C0 and C1 (about 8 min each, 4 runs) would give a spread to judge the 1.9-point change. Not run.

## Update: three seeds
The single-seed comparison above is superseded by `multi_seed_sensitivity_analysis.md` (seeds 42, 123, 2026): C1 minus C0 mean F1 -1.77, mAP50 -0.81, mAP50-95 -2.02 points; direction negative in every seed; seed 42 gave the smallest F1 drop. No significance claim.
