"""Track estimation error between image-estimated and field-verified defect areas."""

from __future__ import annotations


def compute_estimation_delta(estimated_sqm: float, verified_sqm: float) -> dict[str, float | str]:
    est = max(0.0, float(estimated_sqm))
    ver = max(0.0, float(verified_sqm))
    diff = ver - est
    pct_err = (abs(diff) / ver * 100.0) if ver > 1e-6 else 0.0
    direction = "underestimated" if diff > 0.05 else "overestimated" if diff < -0.05 else "accurate"
    return {
        "delta_sqm": round(diff, 3),
        "abs_pct_error": round(pct_err, 2),
        "bias": direction,
    }
