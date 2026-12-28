"""Bounding box format converters, clipping, area computation, and class-agnostic NMS."""

from __future__ import annotations


def xywh_to_xyxy(box: tuple[float, float, float, float]) -> tuple[float, float, float, float]:
    x, y, w, h = box
    return (x, y, x + w, y + h)


def xyxy_to_xywh(box: tuple[float, float, float, float]) -> tuple[float, float, float, float]:
    x1, y1, x2, y2 = box
    return (x1, y1, max(0.0, x2 - x1), max(0.0, y2 - y1))


def clip_xyxy(box: tuple[float, float, float, float], width: float, height: float) -> tuple[float, float, float, float]:
    x1, y1, x2, y2 = box
    return (max(0.0, min(width, x1)), max(0.0, min(height, y1)), max(0.0, min(width, x2)), max(0.0, min(height, y2)))


def yolo_to_xyxy_px(
    cx: float, cy: float, w: float, h: float, img_w: int, img_h: int
) -> tuple[float, float, float, float]:
    bw, bh = w * img_w, h * img_h
    x1, y1 = cx * img_w - bw / 2.0, cy * img_h - bh / 2.0
    return clip_xyxy((x1, y1, x1 + bw, y1 + bh), float(img_w), float(img_h))


def nms_xyxy(
    boxes: list[tuple[float, float, float, float]],
    scores: list[float],
    iou_threshold: float = 0.45,
) -> list[int]:
    """Return kept indices after greedy class-agnostic Non-Maximum Suppression."""
    order = sorted(range(len(boxes)), key=lambda i: scores[i], reverse=True)
    kept: list[int] = []
    for idx in order:
        ax1, ay1, ax2, ay2 = boxes[idx]
        a_area = max(0.0, ax2 - ax1) * max(0.0, ay2 - ay1)
        suppressed = False
        for k in kept:
            bx1, by1, bx2, by2 = boxes[k]
            ix1, iy1 = max(ax1, bx1), max(ay1, by1)
            ix2, iy2 = min(ax2, bx2), min(ay2, by2)
            inter = max(0.0, ix2 - ix1) * max(0.0, iy2 - iy1)
            b_area = max(0.0, bx2 - bx1) * max(0.0, by2 - by1)
            union = max(a_area + b_area - inter, 1e-9)
            if (inter / union) > iou_threshold:
                suppressed = True
                break
        if not suppressed:
            kept.append(idx)
    return kept
