"""Illumination and tree-shadow suppression helper for Indian urban asphalt imagery."""

from __future__ import annotations

import cv2
import numpy as np


def normalize_road_shadows(image_bgr: np.ndarray, kernel_size: int = 51) -> np.ndarray:
    """Suppress broad cast shadows (trees, poles, flyovers) using LAB luminance division."""
    k = max(21, int(kernel_size) | 1)
    lab = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2LAB)
    l_ch, a_ch, b_ch = cv2.split(lab)

    # Estimate low-frequency illumination field via Gaussian blur
    illum = cv2.GaussianBlur(l_ch.astype(np.float32), (k, k), 0)
    illum = np.maximum(illum, 1.0)
    target_mean = float(np.median(l_ch))
    normalized_l = np.clip((l_ch.astype(np.float32) / illum) * target_mean, 0, 255).astype(np.uint8)

    merged = cv2.merge((normalized_l, a_ch, b_ch))
    return cv2.cvtColor(merged, cv2.COLOR_LAB2BGR)


def estimate_shadow_coverage(image_bgr: np.ndarray) -> float:
    """Return fraction [0, 1] of pixels significantly darker than median road luminance."""
    gray = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2GRAY)
    med = float(np.median(gray))
    if med <= 1.0:
        return 0.0
    dark_mask = gray < (med * 0.52)
    return round(float(np.mean(dark_mask)), 4)
