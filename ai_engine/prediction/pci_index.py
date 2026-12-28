"""Simplified IRC:82-inspired Pavement Condition Index (PCI) calculator."""

from __future__ import annotations

from typing import Any

# Deduct-point multipliers per defect type per 100 sqm normalized segment
DEDUCT_WEIGHTS: dict[str, dict[str, float]] = {
    "pothole": {"low": 6.0, "medium": 14.0, "high": 24.0, "critical": 34.0},
    "alligator_crack": {"low": 5.0, "medium": 12.0, "high": 20.0, "critical": 29.0},
    "longitudinal_crack": {"low": 2.5, "medium": 6.0, "high": 10.5, "critical": 15.0},
    "transverse_crack": {"low": 2.5, "medium": 6.0, "high": 10.0, "critical": 14.5},
    "surface_deterioration": {"low": 3.0, "medium": 7.0, "high": 12.0, "critical": 18.0},
    "edge_damage": {"low": 3.5, "medium": 8.0, "high": 14.0, "critical": 20.0},
    "uneven_surface": {"low": 3.0, "medium": 7.5, "high": 13.0, "critical": 19.0},
    "waterlogging": {"low": 4.0, "medium": 9.0, "high": 16.0, "critical": 24.0},
    "damaged_marking": {"low": 1.0, "medium": 2.5, "high": 4.5, "critical": 6.5},
}


def compute_segment_pci(defects: list[dict[str, Any]], segment_area_sqm: float = 350.0) -> dict[str, Any]:
    """Compute a transparent 0–100 PCI score and condition band from defect distresses."""
    total_deduct = 0.0
    breakdown: list[dict[str, Any]] = []
    area_factor = max(0.35, min(2.5, 350.0 / max(segment_area_sqm, 50.0)))

    for d in defects:
        code = str(d.get("defect_class", "other_defect"))
        lvl = str(d.get("severity_level", "medium")).lower()
        base = DEDUCT_WEIGHTS.get(code, {"low": 2.0, "medium": 5.0, "high": 9.0, "critical": 13.0}).get(lvl, 5.0)
        area_sqm = max(0.1, float(d.get("area_sqm", 0.5)))
        deduct = round(min(40.0, base * (0.65 + min(area_sqm / 2.5, 1.0)) * area_factor), 2)
        total_deduct += deduct
        breakdown.append({"defect_class": code, "severity_level": lvl, "deduct_points": deduct})

    # Damped combination curve avoids single-cluster instant 0
    adjusted_deduct = total_deduct if len(defects) <= 2 else total_deduct * 0.86
    pci = round(max(0.0, min(100.0, 100.0 - adjusted_deduct)), 1)

    if pci >= 85:
        rating = "Satisfactory"
    elif pci >= 70:
        rating = "Good"
    elif pci >= 55:
        rating = "Fair"
    elif pci >= 40:
        rating = "Poor"
    elif pci >= 25:
        rating = "Very Poor"
    else:
        rating = "Serious / Failed"

    return {
        "pci_score": pci,
        "condition_rating": rating,
        "raw_deduct_total": round(total_deduct, 2),
        "adjusted_deduct": round(adjusted_deduct, 2),
        "defect_count": len(defects),
        "breakdown": breakdown,
    }
