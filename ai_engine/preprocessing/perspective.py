"""Simple inverse perspective mapping (IPM) bird's-eye warp for road surface inspection."""

from __future__ import annotations

import cv2
import numpy as np


def default_road_trapezoid(width: int, height: int) -> np.ndarray:
    """Return a forward-facing road lane trapezoid in pixel coordinates (TL, TR, BR, BL)."""
    return np.array(
        [
            [width * 0.28, height * 0.48],
            [width * 0.72, height * 0.48],
            [width * 0.96, height * 0.98],
            [width * 0.04, height * 0.98],
        ],
        dtype=np.float32,
    )


def warp_birds_eye(
    image_bgr: np.ndarray,
    src_quad: np.ndarray | None = None,
    output_size: tuple[int, int] = (640, 480),
) -> tuple[np.ndarray, np.ndarray]:
    """Warp a road trapezoid to a top-down rectangular view and return (warped, homography)."""
    h, w = image_bgr.shape[:2]
    src = src_quad.astype(np.float32) if src_quad is not None else default_road_trapezoid(w, h)
    out_w, out_h = output_size
    dst = np.array([[0, 0], [out_w - 1, 0], [out_w - 1, out_h - 1], [0, out_h - 1]], dtype=np.float32)
    mat = cv2.getPerspectiveTransform(src, dst)
    warped = cv2.warpPerspective(image_bgr, mat, (out_w, out_h), flags=cv2.INTER_LINEAR)
    return warped, mat
