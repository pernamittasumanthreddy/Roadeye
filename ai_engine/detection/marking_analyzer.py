"""Lane-marking visibility and paint-wear scorer for road safety audits."""

from __future__ import annotations

from typing import Any

import cv2
import numpy as np


def analyze_lane_markings(image_bgr: np.ndarray) -> dict[str, Any]:
    """Detect white and yellow road striping and estimate visibility / wear state."""
    h, w = image_bgr.shape[:2]
    hsv = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2HSV)

    # White lane paint: low saturation, high value
    white_mask = cv2.inRange(hsv, np.array([0, 0, 190]), np.array([180, 48, 255]))
    # Yellow lane paint
    yellow_mask = cv2.inRange(hsv, np.array([15, 70, 140]), np.array([38, 255, 255]))
    paint = cv2.bitwise_or(white_mask, yellow_mask)

    # Focus on lower 65% road carriageway
    roi = np.zeros((h, w), dtype=np.uint8)
    roi[int(h * 0.35) :, :] = 255
    paint = cv2.bitwise_and(paint, paint, mask=roi)

    paint_ratio = float(np.sum(paint > 0)) / max(float(np.sum(roi > 0)), 1.0)
    contours, _ = cv2.findContours(paint, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    valid_stripes = sum(1 for c in contours if cv2.contourArea(c) >= 40.0)

    if paint_ratio >= 0.035 and valid_stripes >= 1:
        condition = "visible"
        visibility_score = min(100.0, 62.0 + paint_ratio * 450.0)
    elif paint_ratio >= 0.012:
        condition = "faded"
        visibility_score = 35.0 + paint_ratio * 700.0
    else:
        condition = "missing_or_severely_worn"
        visibility_score = paint_ratio * 1500.0

    return {
        "marking_condition": condition,
        "visibility_score": round(max(0.0, min(100.0, visibility_score)), 1),
        "paint_coverage_ratio": round(paint_ratio, 5),
        "stripe_segments_detected": int(valid_stripes),
    }
