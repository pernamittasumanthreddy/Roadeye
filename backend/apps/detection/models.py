"""Module 02: Intelligent Road Damage Detection models."""

from __future__ import annotations

from django.conf import settings
from django.db import models
from utilities.base import TimeStampedModel, validate_image_upload, validate_video_upload


class DamageCategory(TimeStampedModel):
    code = models.CharField(max_length=40, unique=True)
    name = models.CharField(max_length=120)
    short_label = models.CharField(max_length=40)
    description = models.TextField(blank=True)
    base_severity_weight = models.FloatField(default=0.5)
    color_hex = models.CharField(max_length=16, default="#C8794B")
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["-base_severity_weight", "name"]
        verbose_name_plural = "damage categories"

    def __str__(self) -> str:
        return self.name


class DetectionJob(TimeStampedModel):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("processing", "Processing"),
        ("completed", "Completed"),
        ("failed", "Failed"),
    ]
    SOURCE_CHOICES = [
        ("image", "Single Image"),
        ("batch", "Batch Images"),
        ("video", "Inspection Video"),
    ]

    title = models.CharField(max_length=180, default="Road Damage Analysis")
    source_type = models.CharField(max_length=16, choices=SOURCE_CHOICES, default="image")
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default="pending")
    road = models.ForeignKey("roads.Road", on_delete=models.SET_NULL, null=True, blank=True, related_name="detection_jobs")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="detection_jobs")
    engine_mode = models.CharField(max_length=40, default="opencv_cv_baseline")
    model_name = models.CharField(max_length=120, default="RoadEye OpenCV CV Baseline")
    model_version = models.CharField(max_length=48, default="1.0.0-cv-baseline")
    confidence_threshold = models.FloatField(default=0.30)
    video_file = models.FileField(upload_to="uploads/videos/", null=True, blank=True, validators=[validate_video_upload])
    total_images = models.PositiveIntegerField(default=0)
    total_defects = models.PositiveIntegerField(default=0)
    notices = models.JSONField(default=list, blank=True)
    error_message = models.TextField(blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.title} ({self.status})"


class InspectionImage(TimeStampedModel):
    job = models.ForeignKey(DetectionJob, on_delete=models.CASCADE, null=True, blank=True, related_name="images")
    road = models.ForeignKey("roads.Road", on_delete=models.SET_NULL, null=True, blank=True, related_name="inspection_images")
    inspection = models.ForeignKey("inspections.Inspection", on_delete=models.SET_NULL, null=True, blank=True, related_name="images")
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    original_image = models.ImageField(upload_to="uploads/images/", validators=[validate_image_upload])
    enhanced_image = models.ImageField(upload_to="processed/enhanced/", null=True, blank=True)
    annotated_image = models.ImageField(upload_to="processed/annotated/", null=True, blank=True)
    image_width = models.PositiveIntegerField(default=0)
    image_height = models.PositiveIntegerField(default=0)
    perceptual_hash = models.CharField(max_length=32, blank=True, db_index=True)
    is_duplicate_flag = models.BooleanField(default=False)
    duplicate_of = models.ForeignKey("self", on_delete=models.SET_NULL, null=True, blank=True)
    quality_report = models.JSONField(default=dict, blank=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    frame_timestamp_sec = models.FloatField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"Image {self.id} ({self.image_width}x{self.image_height})"


class DamageDetection(TimeStampedModel):
    VERIFY_CHOICES = [
        ("unverified", "Unverified AI Output"),
        ("confirmed", "Confirmed by Engineer"),
        ("adjusted", "Adjusted & Confirmed"),
        ("rejected", "False Positive / Rejected"),
    ]

    image = models.ForeignKey(InspectionImage, on_delete=models.CASCADE, related_name="detections")
    road = models.ForeignKey("roads.Road", on_delete=models.SET_NULL, null=True, blank=True, related_name="damage_detections")
    category = models.ForeignKey(DamageCategory, on_delete=models.PROTECT, related_name="detections")
    defect_code = models.CharField(max_length=40, db_index=True)
    confidence = models.FloatField()
    bbox_x = models.FloatField()
    bbox_y = models.FloatField()
    bbox_w = models.FloatField()
    bbox_h = models.FloatField()
    area_ratio = models.FloatField(default=0.0)
    estimated_area_sqm = models.FloatField(default=0.0)
    estimated_length_m = models.FloatField(default=0.0)
    estimated_width_m = models.FloatField(default=0.0)
    measurement_source = models.CharField(max_length=32, default="image_estimated")
    polygon_norm = models.JSONField(default=list, blank=True)
    evidence_json = models.JSONField(default=dict, blank=True)
    latitude = models.FloatField(null=True, blank=True, db_index=True)
    longitude = models.FloatField(null=True, blank=True, db_index=True)
    verification_status = models.CharField(max_length=24, choices=VERIFY_CHOICES, default="unverified")
    verified_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="verified_detections")
    verified_at = models.DateTimeField(null=True, blank=True)
    verification_notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-created_at", "-confidence"]

    def __str__(self) -> str:
        return f"{self.defect_code} ({self.confidence:.2f})"
