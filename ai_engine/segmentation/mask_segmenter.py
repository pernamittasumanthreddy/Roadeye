"""Surface damage mask segmentation using OpenCV adaptive morphology."""

from __future__ import annotations

from typing import Any

import cv2
import numpy as np


def segment_damage_region(
    image_bgr: np.ndarray,
    bbox: tuple[int, int, int, int] | None = None,
) -> dict[str, Any]:
    """Compute a binary damage mask and normalized polygon outline inside an image or ROI box."""
    h, w = image_bgr.shape[:2]
    if bbox is not None:
        x, y, bw, bh = bbox
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(w, x + bw), min(h, y + bh)
        crop = image_bgr[y0:y1, x0:x1]
    else:
        x0, y0 = 0, 0
        crop = image_bgr

    if crop.size == 0:
        return {"area_ratio": 0.0, "mask_pixels": 0, "polygon": []}

    gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (5, 5), 0)
    adapt = cv2.adaptiveThreshold(
        blur, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 21, 7
    )
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    cleaned = cv2.morphologyEx(adapt, cv2.MORPH_OPEN, kernel)
    cleaned = cv2.morphologyEx(cleaned, cv2.MORPH_CLOSE, kernel)

    contours, _ = cv2.findContours(cleaned, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    mask_pixels = int(np.sum(cleaned > 0))
    total_pixels = max(crop.shape[0] * crop.shape[1], 1)

    polygon: list[list[float]] = []
    if contours:
        largest = max(contours, key=cv2.contourArea)
        peri = cv2.arcLength(largest, True)
        approx = cv2.approxPolyDP(largest, 0.03 * peri, True).reshape(-1, 2)
        polygon = [
            [round((x0 + float(px)) / max(w, 1), 4), round((y0 + float(py)) / max(h, 1), 4)]
            for px, py in approx[:18]
        ]

    return {
        "area_ratio": round(mask_pixels / float(total_pixels), 4),
        "mask_pixels": mask_pixels,
        "polygon": polygon,
    }


def unet_lite_blueprint() -> dict[str, Any]:
    """Documented U-Net-lite segmentation architecture for PyTorch training workflows."""
    return {
        "architecture": "RoadEye-UNet-Lite",
        "encoder_channels": [32, 64, 128, 256],
        "loss": "BCEWithLogitsLoss + SoftDiceLoss",
        "target_metrics": ["IoU", "Dice", "Pixel Accuracy"],
        "input_size": [512, 512],
    }
