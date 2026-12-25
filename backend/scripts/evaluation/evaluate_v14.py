#!/usr/bin/env python3
"""Compare the detector used before (E12) and now (E14) with the method of evaluate_v11.py.

E14 has the same architecture (YOLOv8n), recipe, images, splits and seeds as E12; only the labels differ: one box per
visible piece on the public photographs, and 16 classes instead of 18. E12 also predicts crab_meat_nigiri (2) and
tamago_nigiri_classic (7); these are mapped to kani_nigiri (14) and tamago_nigiri (19) before class-wise NMS.
The record-level part keeps one class per piece as the application does; the box metrics use class-wise NMS only.

Usage: evaluate_v14.py {new,old} OUT_DIR MODEL [MODEL ...]     MODEL: E12_seed42, E14_seed42, ... (42, 123, 2026)
  new  labels of sushi_v14_relabel (piece boxes, 16 classes)
  old  labels of sushi_v11_gunkan_unified with the same two class merges (data/sushi_v11_16class)
"""
import sys
import yaml
import evaluate_v11 as ev

ev.DS = ev.B/"data"/{"new": "sushi_v14_relabel", "old": "sushi_v11_16class"}[sys.argv.pop(1)]
ev.MERGE = {**ev.MERGE, 2: 14, 7: 19}
ev.NAMES = yaml.safe_load((ev.DS/"data.yaml").read_text())["names"]
ev.MODELS = {f"{n}_seed{s}": ev.R/d/f"S3_seed{s}/weights/best.pt" for n, d in (("E12", "sushi_v11"), ("E14", "sushi_v14/yolov8n")) for s in (42, 123, 2026)}
ev.MAIN = ("E12_seed42", "E14_seed42")
ev.CROSS_CLASS_IOU = 0.80  # as in the application, for both detectors; chosen by select_cross_class_iou.py
ev.PUBLIC_TOPPING_UNKNOWN = "v14" in ev.DS.name
ev.main()
