"""Standing-water coverage and drainage-risk analyzer for monsoon road inspections."""

from __future__ import annotations

from typing import Any

import cv2
import numpy as np


def analyze_waterlogging(image_bgr: np.ndarray) -> dict[str, Any]:
    """Estimate smooth, low-saturation reflective puddle area in the lower carriageway."""
    h, w = image_bgr.shape[:2]
    roi = np.zeros((h, w), dtype=np.uint8)
    roi[int(h * 0.40) :, :] = 255

    hsv = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2HSV)
    gray = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2GRAY)
    gx = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)
    grad = cv2.magnitude(gx, gy)

    smooth = (grad < 11.0).astype(np.uint8) * 255
    low_sat = (hsv[:, :, 1] < 55).astype(np.uint8) * 255
    mid_val = ((hsv[:, :, 2] > 90) & (hsv[:, :, 2] < 235)).astype(np.uint8) * 255

    mask = cv2.bitwise_and(smooth, low_sat)
    mask = cv2.bitwise_and(mask, mid_val)
    mask = cv2.bitwise_and(mask, mask, mask=roi)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))

    roi_px = max(float(np.sum(roi > 0)), 1.0)
    coverage = float(np.sum(mask > 0)) / roi_px

    if coverage >= 0.18:
        risk = "severe"
    elif coverage >= 0.08:
        risk = "moderate"
    elif coverage >= 0.025:
        risk = "minor"
    else:
        risk = "none_detected"

    return {
        "waterlogging_risk": risk,
        "coverage_ratio": round(coverage, 4),
        "drainage_action_required": risk in {"severe", "moderate"},
    }
