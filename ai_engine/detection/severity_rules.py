"""Pure rule-based severity band classification aligned with RoadEye taxonomy."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SeverityRule:
    critical_area_sqm: float
    high_area_sqm: float
    medium_area_sqm: float


DEFAULT_RULES: dict[str, SeverityRule] = {
    "pothole": SeverityRule(0.90, 0.45, 0.15),
    "alligator_crack": SeverityRule(2.20, 1.10, 0.40),
    "waterlogging": SeverityRule(4.00, 1.80, 0.60),
    "edge_damage": SeverityRule(1.40, 0.70, 0.25),
    "longitudinal_crack": SeverityRule(1.80, 0.90, 0.30),
    "transverse_crack": SeverityRule(1.60, 0.80, 0.25),
}


def classify_area_band(defect_class: str, area_sqm: float) -> str:
    """Return 'critical', 'high', 'medium', or 'low' from area alone (baseline rule)."""
    rule = DEFAULT_RULES.get(defect_class, SeverityRule(2.0, 1.0, 0.35))
    if area_sqm >= rule.critical_area_sqm:
        return "critical"
    if area_sqm >= rule.high_area_sqm:
        return "high"
    if area_sqm >= rule.medium_area_sqm:
        return "medium"
    return "low"
