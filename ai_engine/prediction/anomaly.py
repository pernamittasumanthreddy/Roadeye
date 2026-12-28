"""Statistical anomaly detection for sudden post-monsoon road defect spikes."""

from __future__ import annotations

import numpy as np


def detect_defect_spikes(series: list[float], z_threshold: float = 2.0) -> list[dict[str, float | int | bool]]:
    """Flag monthly or weekly defect counts exceeding baseline mean by `z_threshold` std devs."""
    if not series:
        return []
    arr = np.asarray(series, dtype=np.float64)
    mean = float(np.mean(arr))
    std = float(np.std(arr))
    results: list[dict[str, float | int | bool]] = []
    for idx, val in enumerate(arr):
        z = (val - mean) / std if std > 1e-6 else 0.0
        results.append(
            {
                "index": idx,
                "value": round(float(val), 2),
                "z_score": round(float(z), 3),
                "is_spike": bool(z >= z_threshold),
            }
        )
    return results
