"""Module 09: Public Complaint and Citizen Reporting Portal."""

from __future__ import annotations

from django.conf import settings
from django.db import models
from utilities.base import TimeStampedModel, validate_image_upload


class PublicComplaint(TimeStampedModel):
    STATUS_CHOICES = [
        ("submitted", "Submitted"),
        ("under_review", "Under Department Review"),
        ("assigned", "Assigned for Repair"),
        ("in_progress", "Repair In Progress"),
        ("resolved", "Resolved"),
        ("closed", "Closed"),
    ]

    tracking_number = models.CharField(max_length=32, unique=True, db_index=True)
    reporter = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="complaints")
    reporter_name = models.CharField(max_length=120)
    reporter_email = models.EmailField(blank=True)
    reporter_phone = models.CharField(max_length=24, blank=True)
    road = models.ForeignKey("roads.Road", on_delete=models.SET_NULL, null=True, blank=True, related_name="complaints")
    ward = models.ForeignKey("accounts.Ward", on_delete=models.SET_NULL, null=True, blank=True, related_name="complaints")
    category_label = models.CharField(max_length=60, default="Pothole")
    title = models.CharField(max_length=180)
    description = models.TextField()
    landmark = models.CharField(max_length=180, blank=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    photo = models.ImageField(upload_to="complaints/", null=True, blank=True, validators=[validate_image_upload])
    status = models.CharField(max_length=24, choices=STATUS_CHOICES, default="submitted", db_index=True)
    possible_duplicate_of = models.ForeignKey("self", on_delete=models.SET_NULL, null=True, blank=True)
    public_response_note = models.TextField(blank=True)
    feedback_rating = models.PositiveSmallIntegerField(null=True, blank=True)
    feedback_comment = models.TextField(blank=True)
    linked_work_order = models.ForeignKey("maintenance.WorkOrder", on_delete=models.SET_NULL, null=True, blank=True, related_name="complaints")

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.tracking_number} – {self.title}"
