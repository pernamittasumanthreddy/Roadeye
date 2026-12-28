"""Precision-Recall curve points and 11-point interpolated Average Precision helper."""

from __future__ import annotations

import numpy as np


def compute_pr_and_ap11(y_true: list[int], scores: list[float]) -> dict[str, float | list[dict[str, float]]]:
    """Compute binary PR curve points and classic VOC 11-point interpolated AP."""
    if not y_true or len(y_true) != len(scores):
        return {"ap11": 0.0, "points": []}
    order = np.argsort(-np.asarray(scores, dtype=np.float64))
    y = np.asarray(y_true, dtype=np.int32)[order]
    total_pos = max(int(np.sum(y == 1)), 1)
    tp = np.cumsum(y == 1)
    fp = np.cumsum(y == 0)
    precisions = tp / np.maximum(tp + fp, 1)
    recalls = tp / total_pos

    ap = 0.0
    for r_thr in np.linspace(0.0, 1.0, 11):
        mask = recalls >= r_thr
        ap += float(np.max(precisions[mask])) if np.any(mask) else 0.0
    ap11 = ap / 11.0

    points = [
        {"recall": round(float(r), 4), "precision": round(float(p), 4)}
        for r, p in zip(recalls, precisions)
    ]
    return {"ap11": round(ap11, 4), "points": points}
