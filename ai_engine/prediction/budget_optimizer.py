"""Cost-benefit greedy repair scheduler optimizing risk reduction under a fixed municipal budget."""

from __future__ import annotations

from typing import Any


def optimize_repair_plan(candidates: list[dict[str, Any]], budget_inr: float) -> dict[str, Any]:
    """Select highest priority-per-rupee repair candidates fitting within `budget_inr`."""
    ranked = sorted(
        (c for c in candidates if float(c.get("estimated_cost_inr", 0)) > 0),
        key=lambda c: float(c.get("priority_score", 0)) / float(c["estimated_cost_inr"]),
        reverse=True,
    )
    selected: list[dict[str, Any]] = []
    deferred: list[dict[str, Any]] = []
    spent = 0.0
    risk_reduced = 0.0

    for item in ranked:
        cost = float(item["estimated_cost_inr"])
        if spent + cost <= budget_inr:
            selected.append(item)
            spent += cost
            risk_reduced += float(item.get("priority_score", 0))
        else:
            deferred.append(item)

    return {
        "budget_inr": round(budget_inr, 2),
        "allocated_inr": round(spent, 2),
        "remaining_inr": round(max(0.0, budget_inr - spent), 2),
        "selected_count": len(selected),
        "deferred_count": len(deferred),
        "total_priority_addressed": round(risk_reduced, 1),
        "selected": selected,
        "deferred": deferred,
    }
