"""Module 03: Transparent Damage Severity Assessment Engine."""

from __future__ import annotations

from django.db import models
from utilities.base import TimeStampedModel

from ai_engine.constants import DEFECT_CLASSES, ROAD_IMPORTANCE_WEIGHTS, SEVERITY_THRESHOLDS


class SeverityAssessment(TimeStampedModel):
    LEVEL_CHOICES = [
        ("critical", "Critical"),
        ("high", "High"),
        ("medium", "Medium"),
        ("low", "Low"),
    ]

    detection = models.OneToOneField(
        "detection.DamageDetection",
        on_delete=models.CASCADE,
        related_name="severity_assessment",
    )
    score = models.FloatField(help_text="0-100 transparent severity score")
    level = models.CharField(max_length=16, choices=LEVEL_CHOICES, db_index=True)
    area_component = models.FloatField(default=0.0)
    type_component = models.FloatField(default=0.0)
    confidence_component = models.FloatField(default=0.0)
    road_importance_component = models.FloatField(default=0.0)
    history_component = models.FloatField(default=0.0)
    is_field_verified = models.BooleanField(default=False)
    verified_area_sqm = models.FloatField(null=True, blank=True)
    verified_depth_cm = models.FloatField(null=True, blank=True)
    explanation = models.TextField(blank=True)

    class Meta:
        ordering = ["-score"]

    def __str__(self) -> str:
        return f"{self.level.upper()} ({self.score:.1f}) for {self.detection_id}"


def evaluate_severity(
    defect_code: str,
    confidence: float,
    estimated_area_sqm: float,
    road_category: str = "arterial",
    prior_defect_count: int = 0,
    verified_area_sqm: float | None = None,
) -> dict:
    """Compute a transparent, deterministic severity score and human-readable rationale."""
    spec = DEFECT_CLASSES.get(defect_code, DEFECT_CLASSES["other_defect"])
    effective_area = verified_area_sqm if verified_area_sqm is not None else estimated_area_sqm
    area_source = "field-verified" if verified_area_sqm is not None else "image-estimated"

    type_pts = spec.base_severity_weight * 34.0  # up to 34
    area_pts = min(effective_area / 1.8, 1.0) * 28.0  # up to 28
    conf_pts = max(0.0, min(confidence, 1.0)) * 12.0  # up to 12
    road_w = ROAD_IMPORTANCE_WEIGHTS.get(road_category, 0.7)
    road_pts = road_w * 16.0  # up to 16
    hist_pts = min(prior_defect_count / 6.0, 1.0) * 10.0  # up to 10

    total = round(max(0.0, min(100.0, type_pts + area_pts + conf_pts + road_pts + hist_pts)), 1)
    if total >= SEVERITY_THRESHOLDS["critical"]:
        level = "critical"
    elif total >= SEVERITY_THRESHOLDS["high"]:
        level = "high"
    elif total >= SEVERITY_THRESHOLDS["medium"]:
        level = "medium"
    else:
        level = "low"

    explanation = (
        f"Scored {total}/100 ({level.upper()}): defect type '{spec.name}' ({type_pts:.1f} pts), "
        f"{area_source} area {effective_area:.2f} sqm ({area_pts:.1f} pts), "
        f"confidence {confidence*100:.0f}% ({conf_pts:.1f} pts), "
        f"road class '{road_category.replace('_', ' ')}' ({road_pts:.1f} pts), "
        f"prior recurrence ({hist_pts:.1f} pts)."
    )
    return {
        "score": total,
        "level": level,
        "area_component": round(area_pts, 2),
        "type_component": round(type_pts, 2),
        "confidence_component": round(conf_pts, 2),
        "road_importance_component": round(road_pts, 2),
        "history_component": round(hist_pts, 2),
        "explanation": explanation,
    }
