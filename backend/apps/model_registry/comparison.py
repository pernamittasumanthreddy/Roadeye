"""Side-by-side AI model evaluation comparison utility."""

from __future__ import annotations

from typing import Any


def compare_eval_metrics(baseline: dict[str, float | None], candidate: dict[str, float | None]) -> dict[str, Any]:
    """Compare RMSE/MAE (lower better) and F1/mAP/R2 (higher better)."""
    deltas: dict[str, float] = {}
    improvements = 0
    regressions = 0

    for key, higher_better in [("mae", False), ("rmse", False), ("r2_score", True), ("f1_score", True), ("map50", True)]:
        b, c = baseline.get(key), candidate.get(key)
        if b is None or c is None:
            continue
        diff = round(float(c) - float(b), 4)
        deltas[key] = diff
        if (higher_better and diff > 0) or (not higher_better and diff < 0):
            improvements += 1
        elif diff != 0:
            regressions += 1

    verdict = "promote" if improvements > regressions else "hold" if improvements == regressions else "reject"
    return {"deltas": deltas, "improvements": improvements, "regressions": regressions, "verdict": verdict}
