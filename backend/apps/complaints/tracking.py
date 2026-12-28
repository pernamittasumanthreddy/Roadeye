"""Public complaint aging bucket & citizen-facing status step helpers."""

from __future__ import annotations

STATUS_STEPS = ("submitted", "under_review", "assigned", "in_progress", "resolved", "closed")


def complaint_age_bucket(days_open: int) -> str:
    if days_open <= 2:
        return "0-2 days"
    if days_open <= 7:
        return "3-7 days"
    if days_open <= 14:
        return "8-14 days"
    return "15+ days (escalation)"


def build_public_timeline(current_status: str) -> list[dict[str, str | bool]]:
    cur_idx = STATUS_STEPS.index(current_status) if current_status in STATUS_STEPS else 0
    return [
        {
            "key": step,
            "label": step.replace("_", " ").title(),
            "done": i < cur_idx or current_status == "closed",
            "active": i == cur_idx and current_status != "closed",
        }
        for i, step in enumerate(STATUS_STEPS)
    ]
