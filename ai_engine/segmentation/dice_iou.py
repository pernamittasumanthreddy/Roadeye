"""Binary segmentation mask evaluation metrics: IoU, Dice, precision, recall, accuracy."""

from __future__ import annotations

import numpy as np


def evaluate_binary_mask(pred_mask: np.ndarray, gt_mask: np.ndarray) -> dict[str, float]:
    pred = np.asarray(pred_mask) > 0
    gt = np.asarray(gt_mask) > 0
    if pred.shape != gt.shape:
        raise ValueError(f"Mask shape mismatch: {pred.shape} vs {gt.shape}")

    tp = float(np.sum(pred & gt))
    fp = float(np.sum(pred & ~gt))
    fn = float(np.sum(~pred & gt))
    tn = float(np.sum(~pred & ~gt))

    iou = tp / max(tp + fp + fn, 1e-9) if (tp + fp + fn) > 0 else 1.0
    dice = (2.0 * tp) / max(2.0 * tp + fp + fn, 1e-9) if (tp + fp + fn) > 0 else 1.0
    precision = tp / max(tp + fp, 1e-9) if (tp + fp) > 0 else 1.0
    recall = tp / max(tp + fn, 1e-9) if (tp + fn) > 0 else 1.0
    acc = (tp + tn) / max(tp + tn + fp + fn, 1.0)
    return {
        "iou": round(iou, 4),
        "dice": round(dice, 4),
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "pixel_accuracy": round(acc, 4),
    }
