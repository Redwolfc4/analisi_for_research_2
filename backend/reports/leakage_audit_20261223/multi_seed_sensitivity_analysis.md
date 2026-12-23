# Multi-seed sensitivity analysis: C0 (v9) vs C1 (v10, gap 30)

Date: 2026-12-23. Seeds 42 (earlier run), 123 and 2026 (this run). Same recipe for all six runs: init `yolov8n.pt`, AdamW, lr0 3e-4, 30 epochs, batch 16, imgsz 640, patience 10, close_mosaic 10, deterministic. The only change between runs of one dataset is the seed. Checkpoint = best validation fitness (Ultralytics default); the test split was used only for the final evaluation, never for selection or tuning. Evaluation: `test_internal` (484 images, 2,083 instances), conf 0.001, IoU 0.6, identical to the earlier protocol and identical images in v9 and v10.

Artifacts: `multi_seed_metrics.csv`, `multi_seed_per_class.csv` (seeds 123, 2026); seed 42 from `metrics_comparison.csv` and `per_class_metrics.csv`. Runs: `backend/runs/sushi_revised_seeds/{C0_v9,C1_v10}_seed{123,2026}/` (weights, results.csv, `experiment_metadata.json`); evaluation plots in `backend/runs/sushi_revised_seeds/_eval/`. Script: `backend/scripts/training/train_multiseed_c0c1.py`. Log: `logs/multiseed_*.log`. No earlier checkpoint or report was overwritten.

## Per-seed results

| Seed | Model | Precision | Recall | F1 | mAP50 | mAP50-95 |
|---|---|---|---|---|---|---|
| 42 | C0 (v9) | 0.9246 | 0.9385 | 0.9315 | 0.9715 | 0.7650 |
| 42 | C1 (v10) | 0.9178 | 0.9388 | 0.9282 | 0.9666 | 0.7462 |
| 123 | C0 (v9) | 0.9552 | 0.9368 | 0.9459 | 0.9748 | 0.7745 |
| 123 | C1 (v10) | 0.9013 | 0.9225 | 0.9118 | 0.9607 | 0.7487 |
| 2026 | C0 (v9) | 0.9355 | 0.9412 | 0.9384 | 0.9705 | 0.7685 |
| 2026 | C1 (v10) | 0.9173 | 0.9284 | 0.9228 | 0.9653 | 0.7524 |

## Difference C1 - C0 per seed

| Metric | Seed 42 | Seed 123 | Seed 2026 | Mean | SD (n=3) |
|---|---|---|---|---|---|
| Precision | -0.0068 | -0.0539 | -0.0182 | -0.0263 | 0.0246 |
| Recall | +0.0003 | -0.0143 | -0.0129 | -0.0090 | 0.0080 |
| F1 | -0.0033 | -0.0341 | -0.0156 | -0.0177 | 0.0155 |
| mAP50 | -0.0049 | -0.0141 | -0.0052 | -0.0081 | 0.0052 |
| mAP50-95 | -0.0188 | -0.0258 | -0.0161 | -0.0202 | 0.0050 |

## Mean and standard deviation per model (3 seeds, sample SD)

| Metric | C0 (v9) | C1 (v10) |
|---|---|---|
| F1 | 0.9386 ± 0.0072 | 0.9209 ± 0.0084 |
| mAP50 | 0.9723 ± 0.0022 | 0.9642 ± 0.0031 |
| mAP50-95 | 0.7693 ± 0.0048 | 0.7491 ± 0.0031 |

## Direction of change

- F1, mAP50 and mAP50-95 are lower for C1 in all three seeds. Precision is lower in all three. Recall is lower in two seeds and unchanged in seed 42 (+0.0003).
- The direction is consistent. The size varies: F1 difference ranges from -0.003 to -0.034, mAP50 from -0.005 to -0.014. Seed 42, used in the earlier single-seed report, gave the smallest F1 and precision difference, so it understated the average.
- mAP50-95 is the most stable metric: -0.016 to -0.026, mean -0.020.
- The C0 spread across seeds (mAP50-95 SD 0.0048) is about four times smaller than the mean C1-C0 difference (0.0202), and the ranges of the two models do not overlap (C0 0.765-0.775, C1 0.746-0.752). This describes these six runs only. With three seeds per arm no significance test or confidence interval is reported and none is claimed.

## Per-class mAP50-95 (C1 - C0, 20 classes with test instances)

Classes 0-9 are public and have identical training data in C0 and C1. Classes 10-20 are private (class 13, gunkan_nori, has 0 test instances and is not evaluable).

| Class | n test | Seed 42 | Seed 123 | Seed 2026 | Mean |
|---|---|---|---|---|---|
| tamago_nigiri_classic (public) | 8 | -0.103 | -0.083 | -0.059 | -0.082 |
| aburi_salmon_nigiri_mayo | 69 | -0.036 | -0.102 | -0.049 | -0.062 |
| tamago_nigiri | 76 | -0.068 | -0.036 | -0.081 | -0.062 |
| tamago_maki | 230 | -0.059 | -0.047 | -0.041 | -0.049 |
| kani_salad_inari | 53 | -0.057 | -0.062 | -0.010 | -0.043 |
| aburi_salmon_nigiri | 125 | +0.063 | -0.129 | -0.052 | -0.040 |
| tamago_kani_uramaki | 186 | -0.046 | -0.040 | -0.024 | -0.037 |
| kani_nigiri | 51 | -0.030 | -0.018 | -0.055 | -0.035 |
| corn_mayo_gunkan | 136 | -0.025 | -0.032 | -0.032 | -0.030 |
| maguro_tuna_nigiri (public) | 43 | -0.032 | -0.049 | -0.007 | -0.029 |
| kappa_maki | 295 | -0.026 | -0.017 | -0.000 | -0.015 |
| crab_meat_nigiri (public) | 8 | -0.011 | +0.026 | -0.028 | -0.005 |
| ebi_shrimp_nigiri (public) | 258 | +0.003 | -0.006 | -0.004 | -0.002 |
| tilapia_nigiri (public) | 16 | +0.018 | -0.011 | -0.002 | +0.002 |
| tobiko_gunkan | 180 | +0.008 | -0.005 | +0.024 | +0.009 |
| salmon_nigiri (public) | 127 | -0.005 | +0.009 | +0.025 | +0.010 |
| hokkigai_surf_clam_nigiri (public) | 42 | +0.021 | +0.009 | +0.002 | +0.011 |
| capelin_roe_gunkan (public) | 72 | +0.007 | +0.004 | +0.022 | +0.011 |
| plain_inari (public) | 75 | -0.015 | +0.004 | +0.063 | +0.017 |
| tako_octopus_nigiri (public) | 33 | +0.016 | +0.072 | -0.014 | +0.025 |

- Mean change over the 10 private classes with test instances: -0.036 (9 of 10 negative on the 3-seed mean). Over the 10 public classes: -0.004; excluding tamago_nigiri_classic (n=8): +0.005.
- The private classes shift more than the public ones, in the direction expected if neighboring frames helped the earlier split. This is a pattern, not a test, and it has three exceptions to keep in view: tamago_nigiri_classic and maguro_tuna_nigiri (public, training data unchanged) also fell in all three seeds, so v10 changes can affect public classes indirectly (class balance, shared features), and aburi_salmon_nigiri changed sign between seeds.
- Classes with n <= 16 (crab_meat_nigiri, tamago_nigiri_classic, tilapia_nigiri) are not interpreted.

## Conclusions that the data support

1. Widening the gap to 30 frames lowered mAP50-95 by 1.6 to 2.6 points and mAP50 by 0.5 to 1.4 points in each of three seeds. The direction is consistent.
2. The size of the drop is small to moderate and varies between seeds for precision and F1.
3. The drop is concentrated in private classes. This is compatible with some benefit from neighboring-frame similarity in the v9 split, but it does not show that leakage was the cause and it does not show that v10 is leakage-free: all private images still come from one recording.
4. gunkan_nori cannot be evaluated (0 test instances).

## Limits

- Three seeds per arm; no significance test, no confidence interval, no p-value reported or claimed.
- Seeds fix initialization of the head and data order only; the dataset split is fixed.
- C0/C1 follow a COCO-init, 30-epoch recipe that differs from the E11-B chain; absolute numbers should not be compared with the manuscript's E11-B figures.
- Run times varied with GPU clock: 2,484 s (C0 seed 123), 2,204 s (C1 seed 123), 1,820 s (C0 seed 2026), 457 s (C1 seed 2026), versus 460-515 s for seed 42. This changes duration only, not the configuration.
- Frame distance is an index, not seconds (fps UNKNOWN).
