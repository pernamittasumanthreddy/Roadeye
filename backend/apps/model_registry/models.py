"""Module 12: AI Model Management Studio (Registry, Versions, Datasets, Evaluations)."""

from __future__ import annotations

from django.conf import settings
from django.db import models
from utilities.base import TimeStampedModel


class TrainingDataset(TimeStampedModel):
    name = models.CharField(max_length=160, unique=True)
    version = models.CharField(max_length=32, default="1.0")
    source_type = models.CharField(max_length=40, default="local_municipal_curated")
    image_count = models.PositiveIntegerField(default=0)
    annotation_count = models.PositiveIntegerField(default=0)
    class_distribution = models.JSONField(default=dict, blank=True)
    is_synthetic_baseline = models.BooleanField(default=False)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.name} v{self.version}"


class AIModel(TimeStampedModel):
    TASK_CHOICES = [
        ("detection", "Object Detection"),
        ("classification", "Image Classification"),
        ("segmentation", "Surface Segmentation"),
        ("prediction", "Deterioration Risk Forecasting"),
    ]
    name = models.CharField(max_length=140, unique=True)
    task_type = models.CharField(max_length=24, choices=TASK_CHOICES, default="detection")
    framework = models.CharField(max_length=60, default="OpenCV")
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class ModelVersion(TimeStampedModel):
    STATUS_CHOICES = [
        ("draft", "Draft"),
        ("evaluated", "Evaluated"),
        ("active", "Active Production"),
        ("archived", "Archived / Rolled Back"),
    ]
    ai_model = models.ForeignKey(AIModel, on_delete=models.CASCADE, related_name="versions")
    version_tag = models.CharField(max_length=48)
    dataset = models.ForeignKey(TrainingDataset, on_delete=models.SET_NULL, null=True, blank=True)
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default="evaluated")
    weights_path = models.CharField(max_length=240, blank=True)
    hyperparameters = models.JSONField(default=dict, blank=True)
    notes = models.TextField(blank=True)
    trained_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        unique_together = ("ai_model", "version_tag")
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.ai_model.name} {self.version_tag}"


class ModelEvaluation(TimeStampedModel):
    model_version = models.ForeignKey(ModelVersion, on_delete=models.CASCADE, related_name="evaluations")
    dataset_label = models.CharField(max_length=120, default="synthetic_baseline")
    is_baseline_benchmark = models.BooleanField(default=True)
    precision = models.FloatField(null=True, blank=True)
    recall = models.FloatField(null=True, blank=True)
    f1_score = models.FloatField(null=True, blank=True)
    map50 = models.FloatField(null=True, blank=True)
    mae = models.FloatField(null=True, blank=True)
    rmse = models.FloatField(null=True, blank=True)
    r2_score = models.FloatField(null=True, blank=True)
    confusion_matrix_json = models.JSONField(default=dict, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-created_at"]
