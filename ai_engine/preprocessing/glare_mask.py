"""Specular glare mask detection and Telea inpainting recovery for wet road frames."""

from __future__ import annotations

import cv2
import numpy as np


def detect_glare_mask(image_bgr: np.ndarray, value_thresh: int = 240, sat_thresh: int = 40) -> np.ndarray:
    """Identify clipped low-saturation specular glare regions (sun or headlights)."""
    hsv = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2HSV)
    mask = ((hsv[:, :, 2] >= value_thresh) & (hsv[:, :, 1] <= sat_thresh)).astype(np.uint8) * 255
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    return cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)


def suppress_glare_inpaint(image_bgr: np.ndarray, max_glare_ratio: float = 0.20) -> tuple[np.ndarray, float]:
    """Inpaint small specular glare patches while avoiding over-smoothing heavily flooded frames."""
    mask = detect_glare_mask(image_bgr)
    ratio = float(np.mean(mask > 0))
    if ratio == 0.0 or ratio > max_glare_ratio:
        return image_bgr.copy(), round(ratio, 4)
    cleaned = cv2.inpaint(image_bgr, mask, inpaintRadius=3, flags=cv2.INPAINT_TELEA)
    return cleaned, round(ratio, 4)
