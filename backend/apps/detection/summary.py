"""Pure aggregation helpers for detection job summaries and confidence histograms."""

from __future__ import annotations

from collections import Counter
from typing import Any


def summarize_detection_batch(defects: list[dict[str, Any]]) -> dict[str, Any]:
    counts = Counter(str(d.get("defect_code", "other_defect")) for d in defects)
    confs = [float(d.get("confidence", 0.0)) for d in defects]
    bins = {"low_0_50": 0, "mid_50_75": 0, "high_75_100": 0}
    for c in confs:
        if c < 0.50:
            bins["low_0_50"] += 1
        elif c < 0.75:
            bins["mid_50_75"] += 1
        else:
            bins["high_75_100"] += 1
    return {
        "total": len(defects),
        "by_class": dict(counts.most_common()),
        "avg_confidence": round(sum(confs) / len(confs), 4) if confs else 0.0,
        "confidence_histogram": bins,
    }
