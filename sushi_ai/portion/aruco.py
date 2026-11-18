#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ArUco Marker Calibration & Metric Scale Utilities
=================================================
Provides standard detection of 50mm ArUco markers (DICT_4X4_50 ID 0)
and calculation of metric conversion factor (px/mm).

Reusable module for Sushi AI Computer Vision.
"""

from typing import Tuple
import cv2
import numpy as np


def detect_aruco_scale(
    image: np.ndarray,
    marker_length_mm: float = 50.0,
    dict_type: int = cv2.aruco.DICT_4X4_50,
) -> Tuple[bool, float]:
    """
    Detects ArUco marker in the image and calculates px_per_mm scale factor.

    Args:
        image: BGR numpy image array.
        marker_length_mm: Physical side length of the square marker in mm.
        dict_type: ArUco predefined dictionary identifier.

    Returns:
        (detected, px_per_mm): True and scale factor if detected; (False, NaN) otherwise.
    """
    try:
        dictionary = cv2.aruco.getPredefinedDictionary(dict_type)
        parameters = cv2.aruco.DetectorParameters()
        detector = cv2.aruco.ArucoDetector(dictionary, parameters)
        corners, ids, _ = detector.detectMarkers(image)

        if ids is not None and len(ids) > 0:
            c = corners[0][0]  # shape (4, 2)
            perimeter = 0.0
            for i in range(4):
                p1 = c[i]
                p2 = c[(i + 1) % 4]
                perimeter += float(np.linalg.norm(p1 - p2))
            # 4 sides of marker_length_mm
            px_per_mm = perimeter / (4.0 * marker_length_mm)
            return True, float(px_per_mm)
    except Exception:
        pass
    return False, float("nan")


def inspect_aruco_presence(
    image: np.ndarray,
    dict_type: int = cv2.aruco.DICT_4X4_50,
) -> bool:
    """
    Lightweight check whether any ArUco marker is visible in the given image.
    """
    try:
        dictionary = cv2.aruco.getPredefinedDictionary(dict_type)
        parameters = cv2.aruco.DetectorParameters()
        detector = cv2.aruco.ArucoDetector(dictionary, parameters)
        corners, ids, _ = detector.detectMarkers(image)
        return ids is not None and len(ids) > 0
    except Exception:
        return False

