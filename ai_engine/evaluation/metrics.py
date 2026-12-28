"""Real evaluation metrics for detection, classification, and regression tasks."""

from __future__ import annotations

from typing import Any

import numpy as np
from sklearn.metrics import (
    confusion_matrix,
    mean_absolute_error,
    mean_squared_error,
    precision_recall_fscore_support,
    r2_score,
)


def bbox_iou(box_a: tuple[float, float, float, float], box_b: tuple[float, float, float, float]) -> float:
    """Compute IoU for (x, y, w, h) bounding boxes."""
    ax, ay, aw, ah = box_a
    bx, by, bw, bh = box_b
    ix1, iy1 = max(ax, bx), max(ay, by)
    ix2, iy2 = min(ax + aw, bx + bw), min(ay + ah, by + bh)
    inter = max(0.0, ix2 - ix1) * max(0.0, iy2 - iy1)
    if inter == 0.0:
        return 0.0
    union = aw * ah + bw * bh - inter
    return inter / max(union, 1e-9)


def evaluate_classification(y_true: list[str], y_pred: list[str], labels: list[str] | None = None) -> dict[str, Any]:
    classes = labels or sorted(set(y_true) | set(y_pred))
    precision, recall, f1, support = precision_recall_fscore_support(
        y_true, y_pred, labels=classes, zero_division=0
    )
    cm = confusion_matrix(y_true, y_pred, labels=classes)
    per_class = {
        cls: {
            "precision": round(float(p), 4),
            "recall": round(float(r), 4),
            "f1": round(float(f), 4),
            "support": int(s),
        }
        for cls, p, r, f, s in zip(classes, precision, recall, f1, support)
    }
    return {
        "labels": classes,
        "macro_precision": round(float(np.mean(precision)), 4),
        "macro_recall": round(float(np.mean(recall)), 4),
        "macro_f1": round(float(np.mean(f1)), 4),
        "per_class": per_class,
        "confusion_matrix": cm.tolist(),
    }


def evaluate_detection_map50(
    ground_truth: list[dict[str, Any]],
    predictions: list[dict[str, Any]],
    iou_threshold: float = 0.5,
) -> dict[str, Any]:
    """Compute real precision, recall, F1, and simplified AP@0.5 across image annotations."""
    gt_by_image: dict[str, list[dict[str, Any]]] = {}
    for g in ground_truth:
        gt_by_image.setdefault(str(g["image_id"]), []).append({**g, "matched": False})

    sorted_preds = sorted(predictions, key=lambda p: float(p.get("confidence", 0.0)), reverse=True)
    tp = np.zeros(len(sorted_preds), dtype=np.float64)
    fp = np.zeros(len(sorted_preds), dtype=np.float64)

    for i, pred in enumerate(sorted_preds):
        candidates = gt_by_image.get(str(pred["image_id"]), [])
        best_iou = 0.0
        best_idx = -1
        for j, gt in enumerate(candidates):
            if gt["matched"] or gt["label"] != pred["label"]:
                continue
            iou = bbox_iou(tuple(pred["bbox"]), tuple(gt["bbox"]))
            if iou > best_iou:
                best_iou = iou
                best_idx = j
        if best_idx >= 0 and best_iou >= iou_threshold:
            tp[i] = 1.0
            candidates[best_idx]["matched"] = True
        else:
            fp[i] = 1.0

    total_gt = max(len(ground_truth), 1)
    cum_tp = np.cumsum(tp)
    cum_fp = np.cumsum(fp)
    recalls = cum_tp / total_gt
    precisions = cum_tp / np.maximum(cum_tp + cum_fp, 1e-9)

    ap50 = float(np.trapezoid(precisions, recalls)) if len(recalls) > 1 else float(precisions[-1] * recalls[-1] if len(recalls) else 0.0)
    final_p = float(precisions[-1]) if len(precisions) else 0.0
    final_r = float(recalls[-1]) if len(recalls) else 0.0
    f1 = 2 * final_p * final_r / max(final_p + final_r, 1e-9)

    return {
        "iou_threshold": iou_threshold,
        "precision": round(final_p, 4),
        "recall": round(final_r, 4),
        "f1": round(f1, 4),
        "ap50": round(max(0.0, min(1.0, ap50)), 4),
        "true_positives": int(np.sum(tp)),
        "false_positives": int(np.sum(fp)),
        "ground_truth_count": len(ground_truth),
    }


def evaluate_regression(y_true: np.ndarray, y_pred: np.ndarray) -> dict[str, float]:
    return {
        "mae": round(float(mean_absolute_error(y_true, y_pred)), 4),
        "rmse": round(float(np.sqrt(mean_squared_error(y_true, y_pred))), 4),
        "r2": round(float(r2_score(y_true, y_pred)), 4),
    }
