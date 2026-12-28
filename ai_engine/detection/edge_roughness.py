"""Carriageway shoulder and kerb-edge roughness scorer."""

from __future__ import annotations

import cv2
import numpy as np


def compute_edge_roughness(image_bgr: np.ndarray, margin_ratio: float = 0.12) -> dict[str, float | str]:
    """Compare edge fragment density on left/right shoulders relative to center asphalt."""
    gray = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2GRAY) if image_bgr.ndim == 3 else image_bgr
    h, w = gray.shape
    edges = cv2.Canny(cv2.GaussianBlur(gray, (5, 5), 0), 75, 170)
    y0 = int(h * 0.55)
    mw = max(4, int(w * margin_ratio))
    left_d = float(np.mean(edges[y0:, :mw] > 0))
    right_d = float(np.mean(edges[y0:, w - mw :] > 0))
    center_d = float(np.mean(edges[y0:, int(w * 0.35) : int(w * 0.65)] > 0))
    excess = max(left_d, right_d) - center_d
    side = "left" if left_d >= right_d else "right"
    status = "severe_edge_wear" if excess > 0.08 else "moderate_edge_wear" if excess > 0.035 else "intact"
    return {
        "left_density": round(left_d, 4),
        "right_density": round(right_d, 4),
        "center_baseline": round(center_d, 4),
        "critical_side": side,
        "status": status,
    }
