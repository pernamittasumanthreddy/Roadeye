"""Quantitative crack geometry, dominant orientation, and fatigue-index helpers."""

from __future__ import annotations

from typing import Any

import cv2
import numpy as np


def analyze_crack_geometry(patch_bgr: np.ndarray) -> dict[str, Any]:
    """Compute dominant fracture angle, elongation, density, and tortuosity proxy on a road crop."""
    if patch_bgr.size == 0:
        return {
            "dominant_orientation": "unknown",
            "dominant_angle_deg": 0.0,
            "crack_density": 0.0,
            "elongation_ratio": 1.0,
            "branch_junction_proxy": 0,
        }

    gray = cv2.cvtColor(patch_bgr, cv2.COLOR_BGR2GRAY) if patch_bgr.ndim == 3 else patch_bgr
    smooth = cv2.GaussianBlur(gray, (5, 5), 0)
    blackhat = cv2.morphologyEx(smooth, cv2.MORPH_BLACKHAT, cv2.getStructuringElement(cv2.MORPH_RECT, (11, 11)))
    thresh_val = max(20.0, float(np.percentile(blackhat, 88)))
    _, mask = cv2.threshold(blackhat, thresh_val, 255, cv2.THRESH_BINARY)
    density = float(np.mean(mask > 0))

    gx = cv2.Sobel(smooth, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(smooth, cv2.CV_32F, 0, 1, ksize=3)
    mag, ang = cv2.cartToPolar(gx, gy, angleInDegrees=True)
    # Collapse angles to [0, 180) and measure edge orientation orthogonal to gradient
    edge_ang = (ang + 90.0) % 180.0
    weights = np.where(mask > 0, mag, 0.0)

    if float(np.sum(weights)) <= 1e-6:
        return {
            "dominant_orientation": "indeterminate",
            "dominant_angle_deg": 0.0,
            "crack_density": round(density, 4),
            "elongation_ratio": 1.0,
            "branch_junction_proxy": 0,
        }

    hist, edges = np.histogram(edge_ang, bins=18, range=(0.0, 180.0), weights=weights)
    peak_idx = int(np.argmax(hist))
    dominant_deg = float((edges[peak_idx] + edges[peak_idx + 1]) / 2.0)

    # Spread across bins differentiates directional cracks from alligator fatigue meshes
    norm_hist = hist / max(float(np.sum(hist)), 1e-6)
    entropy = float(-np.sum(norm_hist * np.log2(np.maximum(norm_hist, 1e-9))))

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    elongation = 1.0
    if contours:
        largest = max(contours, key=cv2.contourArea)
        if len(largest) >= 5:
            (_, _), (ma, MA), _ = cv2.fitEllipse(largest)
            elongation = float(max(ma, MA) / max(min(ma, MA), 1.0))

    if entropy > 3.65 and density > 0.10:
        label = "multidirectional_fatigue"
    elif 60.0 <= dominant_deg <= 120.0:
        label = "longitudinal"
    elif dominant_deg <= 30.0 or dominant_deg >= 150.0:
        label = "transverse"
    else:
        label = "diagonal"

    num_labels, _ = cv2.connectedComponents(mask)
    return {
        "dominant_orientation": label,
        "dominant_angle_deg": round(dominant_deg, 1),
        "orientation_entropy": round(entropy, 3),
        "crack_density": round(density, 4),
        "elongation_ratio": round(elongation, 2),
        "branch_junction_proxy": max(0, int(num_labels - 1)),
    }
