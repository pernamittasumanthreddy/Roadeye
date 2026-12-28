"""Modules 07 & 08: Maintenance, Repair Work Orders, Contractors, and Priority Engine."""

from __future__ import annotations

from django.conf import settings
from django.db import models
from utilities.base import TimeStampedModel, validate_image_upload


class Contractor(TimeStampedModel):
    name = models.CharField(max_length=160, unique=True)
    registration_number = models.CharField(max_length=64, unique=True)
    contact_person = models.CharField(max_length=120)
    phone = models.CharField(max_length=24)
    email = models.EmailField()
    specialization = models.CharField(max_length=140, default="Bituminous Hot-Mix & Cold Patch")
    rating = models.FloatField(default=4.2)
    active_crews = models.PositiveSmallIntegerField(default=2)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class WorkOrder(TimeStampedModel):
    STATUS_CHOICES = [
        ("reported", "Reported Damage"),
        ("ai_analyzed", "AI Analyzed"),
        ("verified", "Engineer Verified"),
        ("approved", "Repair Approved"),
        ("assigned", "Work Order Assigned"),
        ("in_progress", "Repair Execution"),
        ("qa_review", "Quality Verification"),
        ("closed", "Closed"),
    ]
    PRIORITY_CHOICES = [
        ("critical", "Critical"),
        ("high", "High"),
        ("medium", "Medium"),
        ("low", "Low"),
    ]

    order_number = models.CharField(max_length=32, unique=True, db_index=True)
    title = models.CharField(max_length=200)
    road = models.ForeignKey("roads.Road", on_delete=models.CASCADE, related_name="work_orders")
    detection = models.ForeignKey("detection.DamageDetection", on_delete=models.SET_NULL, null=True, blank=True, related_name="work_orders")
    contractor = models.ForeignKey(Contractor, on_delete=models.SET_NULL, null=True, blank=True, related_name="work_orders")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="created_work_orders")
    assigned_team = models.CharField(max_length=120, blank=True)
    status = models.CharField(max_length=24, choices=STATUS_CHOICES, default="reported", db_index=True)
    priority_level = models.CharField(max_length=16, choices=PRIORITY_CHOICES, default="medium", db_index=True)
    priority_score = models.FloatField(default=50.0)
    priority_explanation = models.TextField(blank=True)
    estimated_cost_inr = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    actual_cost_inr = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    materials_required = models.JSONField(default=list, blank=True)
    target_completion_date = models.DateField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-priority_score", "-created_at"]

    def __str__(self) -> str:
        return f"{self.order_number} – {self.title}"


class RepairActivity(TimeStampedModel):
    work_order = models.ForeignKey(WorkOrder, on_delete=models.CASCADE, related_name="activities")
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    status_from = models.CharField(max_length=24, blank=True)
    status_to = models.CharField(max_length=24)
    note = models.TextField(blank=True)

    class Meta:
        ordering = ["-created_at"]


class RepairEvidence(TimeStampedModel):
    STAGE_CHOICES = [("before", "Before Repair"), ("during", "During Repair"), ("after", "After Repair")]
    work_order = models.ForeignKey(WorkOrder, on_delete=models.CASCADE, related_name="evidence")
    stage = models.CharField(max_length=12, choices=STAGE_CHOICES, default="before")
    photo = models.ImageField(upload_to="evidence/repairs/", validators=[validate_image_upload])
    caption = models.CharField(max_length=200, blank=True)
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        ordering = ["created_at"]


def compute_repair_priority(
    severity_score: float,
    daily_traffic: int = 8000,
    near_critical_infra: bool = False,
    open_complaints: int = 0,
    recurrence_count: int = 0,
    delay_days: int = 0,
) -> dict:
    """Explainable multi-factor repair priority algorithm (0-100)."""
    sev_pts = min(severity_score, 100.0) * 0.42  # max 42
    traffic_pts = min(daily_traffic / 40000.0, 1.0) * 18.0  # max 18
    infra_pts = 14.0 if near_critical_infra else 0.0  # max 14
    complaint_pts = min(open_complaints / 8.0, 1.0) * 10.0  # max 10
    recurrence_pts = min(recurrence_count / 6.0, 1.0) * 8.0  # max 8
    delay_pts = min(delay_days / 45.0, 1.0) * 8.0  # max 8

    total = round(min(100.0, sev_pts + traffic_pts + infra_pts + complaint_pts + recurrence_pts + delay_pts), 1)
    level = "critical" if total >= 74 else "high" if total >= 54 else "medium" if total >= 34 else "low"

    reasons = [f"severity {severity_score:.0f}/100 ({sev_pts:.1f} pts)"]
    if near_critical_infra:
        reasons.append("adjacent to critical public infrastructure (+14.0 pts)")
    if traffic_pts >= 8:
        reasons.append(f"high daily traffic ~{daily_traffic:,} veh/day ({traffic_pts:.1f} pts)")
    if open_complaints > 0:
        reasons.append(f"{open_complaints} open citizen complaint(s) ({complaint_pts:.1f} pts)")
    if recurrence_count > 0:
        reasons.append(f"{recurrence_count} recurring defect(s) ({recurrence_pts:.1f} pts)")
    if delay_days > 0:
        reasons.append(f"{delay_days} days pending ({delay_pts:.1f} pts)")

    return {
        "priority_score": total,
        "priority_level": level,
        "priority_explanation": f"Priority {total}/100 ({level.upper()}): " + "; ".join(reasons) + ".",
    }
