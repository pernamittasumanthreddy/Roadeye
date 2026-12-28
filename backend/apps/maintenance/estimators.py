"""Preliminary INR repair cost & bituminous material estimator (indicative PWD schedule rates)."""

from __future__ import annotations

from typing import Any

# Indicative unit rates in INR per sqm (for planning estimates only; not tender quotes)
UNIT_RATE_INR_PER_SQM: dict[str, float] = {
    "pothole": 1850.0,
    "alligator_crack": 1450.0,
    "surface_deterioration": 950.0,
    "edge_damage": 1600.0,
    "waterlogging": 2200.0,
    "longitudinal_crack": 650.0,
    "transverse_crack": 650.0,
    "damaged_marking": 420.0,
    "uneven_surface": 1200.0,
}


def estimate_repair_cost(defect_code: str, area_sqm: float, mobilization_inr: float = 8500.0) -> dict[str, Any]:
    area = max(0.1, float(area_sqm))
    rate = UNIT_RATE_INR_PER_SQM.get(defect_code, 1100.0)
    direct = area * rate
    total = round(direct + mobilization_inr, 2)
    cold_mix_kg = round(area * 38.0, 1) if defect_code in {"pothole", "edge_damage"} else 0.0
    return {
        "defect_code": defect_code,
        "area_sqm": round(area, 2),
        "unit_rate_inr": rate,
        "mobilization_inr": mobilization_inr,
        "estimated_total_inr": total,
        "indicative_cold_mix_kg": cold_mix_kg,
        "note": "Indicative planning estimate; confirm with verified field quantities and PWD SoR.",
    }
