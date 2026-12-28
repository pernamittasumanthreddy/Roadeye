"""IRC:82 field inspection checklist completeness scorer."""

from __future__ import annotations

REQUIRED_KEYS = (
    "surface_potholes",
    "cracking_pattern",
    "shoulder_condition",
    "waterlogging_risk",
    "safety_signage",
)


def score_inspection_checklist(checklist: dict) -> dict[str, float | bool | list[str]]:
    missing = [k for k in REQUIRED_KEYS if not checklist.get(k)]
    completed = len(REQUIRED_KEYS) - len(missing)
    pct = round(completed / len(REQUIRED_KEYS) * 100.0, 1)
    return {
        "completion_pct": pct,
        "is_complete": len(missing) == 0,
        "missing_items": missing,
    }
