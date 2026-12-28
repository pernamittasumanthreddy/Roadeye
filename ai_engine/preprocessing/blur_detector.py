"""Focus and motion-blur scoring helpers using Tenengrad and high-frequency FFT energy."""

from __future__ import annotations

import cv2
import numpy as np


def tenengrad_score(image_bgr: np.ndarray) -> float:
    """Compute mean squared Sobel gradient magnitude (higher means sharper)."""
    gray = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2GRAY) if image_bgr.ndim == 3 else image_bgr
    gx = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)
    return round(float(np.mean(gx * gx + gy * gy)), 2)


def fft_high_freq_ratio(image_bgr: np.ndarray, center_radius: int = 20) -> float:
    """Ratio of high-frequency spectral energy outside a low-frequency center square."""
    gray = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2GRAY) if image_bgr.ndim == 3 else image_bgr
    f = np.fft.fftshift(np.fft.fft2(gray.astype(np.float32)))
    mag = np.abs(f)
    h, w = mag.shape
    cy, cx = h // 2, w // 2
    r = max(2, min(center_radius, cy - 1, cx - 1))
    total = float(np.sum(mag)) + 1e-6
    low = float(np.sum(mag[cy - r : cy + r, cx - r : cx + r]))
    return round(max(0.0, min(1.0, (total - low) / total)), 4)


def is_frame_usable(image_bgr: np.ndarray, min_tenengrad: float = 180.0) -> dict[str, float | bool]:
    score = tenengrad_score(image_bgr)
    hf = fft_high_freq_ratio(image_bgr)
    return {"tenengrad": score, "fft_high_freq_ratio": hf, "usable": score >= min_tenengrad}
