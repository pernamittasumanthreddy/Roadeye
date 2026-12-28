"""Deterministic image augmentation pipeline with bounding-box transforms for training."""

from __future__ import annotations

from dataclasses import dataclass

import cv2
import numpy as np


@dataclass(frozen=True)
class AugBox:
    """Normalized YOLO-style bounding box (cx, cy, w, h) in [0, 1]."""

    class_id: int
    cx: float
    cy: float
    w: float
    h: float


def horizontal_flip(image_bgr: np.ndarray, boxes: list[AugBox]) -> tuple[np.ndarray, list[AugBox]]:
    flipped = cv2.flip(image_bgr, 1)
    out_boxes = [AugBox(b.class_id, round(1.0 - b.cx, 6), b.cy, b.w, b.h) for b in boxes]
    return flipped, out_boxes


def adjust_brightness_contrast(
    image_bgr: np.ndarray, alpha: float = 1.0, beta: float = 0.0
) -> np.ndarray:
    alpha = float(np.clip(alpha, 0.5, 1.6))
    beta = float(np.clip(beta, -55.0, 55.0))
    return cv2.convertScaleAbs(image_bgr, alpha=alpha, beta=beta)


def add_motion_blur(image_bgr: np.ndarray, kernel_size: int = 7) -> np.ndarray:
    k = max(3, int(kernel_size) | 1)
    kernel = np.zeros((k, k), dtype=np.float32)
    kernel[k // 2, :] = 1.0 / k
    return cv2.filter2D(image_bgr, -1, kernel)


def simulate_monsoon_rain(
    image_bgr: np.ndarray, streaks: int = 120, seed: int = 42
) -> np.ndarray:
    """Overlay subtle diagonal rain streaks to stress-test monsoon road detection robustness."""
    rng = np.random.default_rng(seed)
    h, w = image_bgr.shape[:2]
    overlay = image_bgr.copy()
    for _ in range(max(0, streaks)):
        x = int(rng.integers(0, max(1, w)))
        y = int(rng.integers(0, max(1, h)))
        length = int(rng.integers(12, 28))
        x2 = min(w - 1, x + max(2, length // 4))
        y2 = min(h - 1, y + length)
        cv2.line(overlay, (x, y), (x2, y2), (210, 210, 205), 1, cv2.LINE_AA)
    return cv2.addWeighted(overlay, 0.35, image_bgr, 0.65, 0)


def apply_training_augmentation(
    image_bgr: np.ndarray,
    boxes: list[AugBox],
    seed: int = 42,
) -> tuple[np.ndarray, list[AugBox], list[str]]:
    """Apply a reproducible stochastic sequence of pavement-safe augmentations."""
    rng = np.random.default_rng(seed)
    img = image_bgr.copy()
    cur_boxes = list(boxes)
    applied: list[str] = []

    if rng.random() < 0.5:
        img, cur_boxes = horizontal_flip(img, cur_boxes)
        applied.append("horizontal_flip")

    alpha = float(rng.uniform(0.82, 1.22))
    beta = float(rng.uniform(-18.0, 18.0))
    img = adjust_brightness_contrast(img, alpha=alpha, beta=beta)
    applied.append(f"brightness_contrast({alpha:.2f},{beta:.1f})")

    if rng.random() < 0.35:
        img = add_motion_blur(img, kernel_size=5)
        applied.append("motion_blur")

    if rng.random() < 0.3:
        img = simulate_monsoon_rain(img, streaks=90, seed=int(rng.integers(0, 10000)))
        applied.append("monsoon_rain")

    return img, cur_boxes, applied
