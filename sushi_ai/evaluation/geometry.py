#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Geometric Metrics & Bounding Box Utilities for Sushi AI.
Implements Standard IoU (Jaccard Index) and Hierarchical Containment Ratio.
"""

from typing import List, Sequence, Union

BoundingBox = Sequence[Union[int, float]]  # [xmin, ymin, xmax, ymax]


def calculate_standard_iou(box_a: BoundingBox, box_b: BoundingBox) -> float:
    """
    Calculate Standard IoU (Jaccard Index): Area(Intersection) / Area(Union).
    Format: [xmin, ymin, xmax, ymax].
    """
    inter_xmin = max(box_a[0], box_b[0])
    inter_ymin = max(box_a[1], box_b[1])
    inter_xmax = min(box_a[2], box_b[2])
    inter_ymax = min(box_a[3], box_b[3])

    inter_w = max(0.0, inter_xmax - inter_xmin)
    inter_h = max(0.0, inter_ymax - inter_ymin)
    inter_area = inter_w * inter_h

    area_a = max(1e-6, (box_a[2] - box_a[0]) * (box_a[3] - box_a[1]))
    area_b = max(1e-6, (box_b[2] - box_b[0]) * (box_b[3] - box_b[1]))

    union_area = area_a + area_b - inter_area
    return float(inter_area / union_area) if union_area > 0 else 0.0


def calculate_containment_ratio(box_child: BoundingBox, box_parent: BoundingBox) -> float:
    """
    Calculate Containment Ratio: Area(Intersection) / Area(box_child).
    Measures what proportion of the child bounding box (e.g. topping)
    is geometrically enveloped within the parent bounding box (e.g. dish).
    Format: [xmin, ymin, xmax, ymax].
    """
    inter_xmin = max(box_child[0], box_parent[0])
    inter_ymin = max(box_child[1], box_parent[1])
    inter_xmax = min(box_child[2], box_parent[2])
    inter_ymax = min(box_child[3], box_parent[3])

    inter_w = max(0.0, inter_xmax - inter_xmin)
    inter_h = max(0.0, inter_ymax - inter_ymin)
    inter_area = inter_w * inter_h

    child_area = max(1e-6, (box_child[2] - box_child[0]) * (box_child[3] - box_child[1]))
    return float(inter_area / child_area)

