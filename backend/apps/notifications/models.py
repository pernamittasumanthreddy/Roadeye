"""Module 13: In-app notifications and alert delivery."""

from __future__ import annotations

from django.conf import settings
from django.db import models
from utilities.base import TimeStampedModel


class Notification(TimeStampedModel):
    TYPE_CHOICES = [
        ("critical_damage", "Critical Damage Alert"),
        ("inspection_assigned", "Inspection Assigned"),
        ("work_order_update", "Work Order Update"),
        ("repair_completed", "Repair Completed"),
        ("complaint_update", "Complaint Status Update"),
        ("model_update", "AI Model Update"),
        ("system", "System Notice"),
    ]
    recipient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications")
    notification_type = models.CharField(max_length=32, choices=TYPE_CHOICES, default="system")
    title = models.CharField(max_length=160)
    message = models.TextField()
    is_read = models.BooleanField(default=False, db_index=True)
    link_url = models.CharField(max_length=240, blank=True)
    severity = models.CharField(max_length=16, default="info")

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"[{self.notification_type}] {self.title}"
