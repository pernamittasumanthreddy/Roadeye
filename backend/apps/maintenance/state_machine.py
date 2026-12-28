"""Work-order lifecycle state transition guards."""

from __future__ import annotations

ALLOWED_TRANSITIONS: dict[str, frozenset[str]] = {
    "reported": frozenset({"ai_analyzed", "verified", "approved"}),
    "ai_analyzed": frozenset({"verified", "approved", "closed"}),
    "verified": frozenset({"approved", "assigned"}),
    "approved": frozenset({"assigned", "in_progress"}),
    "assigned": frozenset({"in_progress", "qa_review"}),
    "in_progress": frozenset({"qa_review", "closed"}),
    "qa_review": frozenset({"in_progress", "closed"}),
    "closed": frozenset(),
}


def can_transition(current_status: str, target_status: str) -> bool:
    if current_status == target_status:
        return True
    return target_status in ALLOWED_TRANSITIONS.get(current_status, frozenset())
