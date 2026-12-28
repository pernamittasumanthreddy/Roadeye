"""Shared abstract models and upload validators for RoadEye backend."""

from __future__ import annotations

import uuid
from pathlib import Path

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
ALLOWED_VIDEO_EXTENSIONS = {".mp4", ".avi", ".mov", ".mkv", ".webm"}


class TimeStampedModel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class SoftDeleteModel(TimeStampedModel):
    is_deleted = models.BooleanField(default=False, db_index=True)
    deleted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        abstract = True


def validate_image_upload(file_obj) -> None:
    ext = Path(file_obj.name).suffix.lower()
    if ext not in ALLOWED_IMAGE_EXTENSIONS:
        raise ValidationError(
            f"Unsupported image extension '{ext}'. Allowed: {', '.join(sorted(ALLOWED_IMAGE_EXTENSIONS))}."
        )
    max_bytes = getattr(settings, "ROADEYE_MAX_UPLOAD_MB", 25) * 1024 * 1024
    if file_obj.size > max_bytes:
        raise ValidationError(f"Image exceeds maximum allowed size of {settings.ROADEYE_MAX_UPLOAD_MB} MB.")


def validate_video_upload(file_obj) -> None:
    ext = Path(file_obj.name).suffix.lower()
    if ext not in ALLOWED_VIDEO_EXTENSIONS:
        raise ValidationError(
            f"Unsupported video extension '{ext}'. Allowed: {', '.join(sorted(ALLOWED_VIDEO_EXTENSIONS))}."
        )
    max_bytes = getattr(settings, "ROADEYE_MAX_VIDEO_MB", 100) * 1024 * 1024
    if file_obj.size > max_bytes:
        raise ValidationError(f"Video exceeds maximum allowed size of {settings.ROADEYE_MAX_VIDEO_MB} MB.")


def get_client_ip(request) -> str:
    xff = request.META.get("HTTP_X_FORWARDED_FOR")
    if xff:
        return xff.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR", "")
