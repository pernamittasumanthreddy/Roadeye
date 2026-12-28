"""Module 06: Field Inspection Management."""

from __future__ import annotations

from django.conf import settings
from django.db import models
from utilities.base import TimeStampedModel


class Inspection(TimeStampedModel):
    STATUS_CHOICES = [
        ("scheduled", "Scheduled"),
        ("in_progress", "In Progress"),
        ("submitted", "Submitted for Verification"),
        ("verified", "Engineer Verified"),
        ("closed", "Closed"),
    ]

    reference_code = models.CharField(max_length=32, unique=True, db_index=True)
    road = models.ForeignKey("roads.Road", on_delete=models.CASCADE, related_name="inspections")
    inspector = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="assigned_inspections")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="created_inspections")
    scheduled_date = models.DateField()
    completed_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="scheduled", db_index=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    weather_condition = models.CharField(max_length=60, default="Clear / Dry")
    surface_observations = models.TextField(blank=True)
    inspector_notes = models.TextField(blank=True)
    summary = models.TextField(blank=True)
    checklist_json = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["-scheduled_date", "-created_at"]

    def __str__(self) -> str:
        return f"{self.reference_code} – {self.road.name}"
