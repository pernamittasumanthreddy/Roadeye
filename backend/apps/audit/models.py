"""Module 14: Audit Trails, System Settings, Error Logs, and Health Monitoring."""

from __future__ import annotations

from django.conf import settings
from django.db import models
from utilities.base import TimeStampedModel


class AuditLog(TimeStampedModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    action = models.CharField(max_length=200)
    resource_type = models.CharField(max_length=64, db_index=True)
    status_code = models.PositiveSmallIntegerField(default=200)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=255, blank=True)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["-created_at"]


class ErrorLog(TimeStampedModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    path = models.CharField(max_length=255)
    method = models.CharField(max_length=12)
    error_type = models.CharField(max_length=120)
    message = models.TextField()
    traceback_text = models.TextField(blank=True)

    class Meta:
        ordering = ["-created_at"]


class SystemSetting(TimeStampedModel):
    key = models.CharField(max_length=100, unique=True)
    value_json = models.JSONField(default=dict)
    category = models.CharField(max_length=48, default="general")
    description = models.CharField(max_length=240, blank=True)
    updated_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        ordering = ["category", "key"]
