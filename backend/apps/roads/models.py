"""Module 04: Road Asset Registry & condition history (GeoJSON/PostGIS-compatible)."""

from __future__ import annotations

from django.db import models
from utilities.base import SoftDeleteModel, TimeStampedModel

from apps.accounts.models import Department, Municipality, Ward


class Road(SoftDeleteModel):
    CATEGORY_CHOICES = [
        ("national_highway", "National Highway"),
        ("state_highway", "State Highway"),
        ("arterial", "Arterial Road"),
        ("sub_arterial", "Sub-Arterial Road"),
        ("collector", "Collector Street"),
        ("local", "Local Residential Road"),
        ("service", "Service Lane"),
    ]
    SURFACE_CHOICES = [
        ("bituminous", "Bituminous / Asphalt"),
        ("concrete", "Cement Concrete (CC)"),
        ("wbm", "Water Bound Macadam"),
        ("interlocking", "Interlocking Paver"),
        ("composite", "Composite Pavement"),
    ]

    road_code = models.CharField(max_length=40, unique=True, db_index=True)
    name = models.CharField(max_length=180, db_index=True)
    category = models.CharField(max_length=32, choices=CATEGORY_CHOICES, default="arterial")
    surface_type = models.CharField(max_length=32, choices=SURFACE_CHOICES, default="bituminous")
    municipality = models.ForeignKey(Municipality, on_delete=models.CASCADE, related_name="roads")
    ward = models.ForeignKey(Ward, on_delete=models.CASCADE, related_name="roads")
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True, related_name="roads")
    locality = models.CharField(max_length=140, blank=True)
    length_km = models.FloatField(default=1.0)
    width_meters = models.FloatField(default=7.5)
    lanes = models.PositiveSmallIntegerField(default=2)
    construction_year = models.PositiveIntegerField(default=2018)
    last_maintenance_date = models.DateField(null=True, blank=True)
    daily_traffic_estimate = models.PositiveIntegerField(default=5000)
    near_critical_infra = models.BooleanField(default=False, help_text="Hospital, school, fire station, or metro corridor nearby")
    critical_infra_note = models.CharField(max_length=200, blank=True)
    health_index = models.FloatField(default=82.0, help_text="0 (failed) to 100 (excellent)")
    monsoon_exposure = models.FloatField(default=0.55)
    start_latitude = models.FloatField()
    start_longitude = models.FloatField()
    end_latitude = models.FloatField()
    end_longitude = models.FloatField()
    geometry_geojson = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["road_code"]

    def __str__(self) -> str:
        return f"{self.road_code} – {self.name}"


class RoadSegment(TimeStampedModel):
    road = models.ForeignKey(Road, on_delete=models.CASCADE, related_name="segments")
    segment_code = models.CharField(max_length=48, unique=True)
    label = models.CharField(max_length=120)
    start_chainage_km = models.FloatField(default=0.0)
    end_chainage_km = models.FloatField(default=0.5)
    center_latitude = models.FloatField()
    center_longitude = models.FloatField()
    condition_score = models.FloatField(default=80.0)
    last_inspected_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["road", "start_chainage_km"]

    def __str__(self) -> str:
        return f"{self.segment_code} ({self.label})"


class RoadConditionHistory(TimeStampedModel):
    road = models.ForeignKey(Road, on_delete=models.CASCADE, related_name="condition_history")
    recorded_date = models.DateField(db_index=True)
    health_index = models.FloatField()
    defect_count = models.PositiveIntegerField(default=0)
    critical_defect_count = models.PositiveIntegerField(default=0)
    notes = models.CharField(max_length=240, blank=True)

    class Meta:
        ordering = ["recorded_date"]
        verbose_name_plural = "road condition histories"
