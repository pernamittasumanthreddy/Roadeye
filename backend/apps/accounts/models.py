"""Module 01: Authentication, RBAC roles, municipal hierarchy, and session history."""

from __future__ import annotations

import secrets
import uuid

from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.utils import timezone
from utilities.base import TimeStampedModel


class Municipality(TimeStampedModel):
    name = models.CharField(max_length=160, unique=True)
    code = models.CharField(max_length=32, unique=True)
    state = models.CharField(max_length=80)
    city = models.CharField(max_length=80)
    center_latitude = models.FloatField(default=17.3850)
    center_longitude = models.FloatField(default=78.4867)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "municipalities"

    def __str__(self) -> str:
        return f"{self.name} ({self.state})"


class Department(TimeStampedModel):
    municipality = models.ForeignKey(Municipality, on_delete=models.CASCADE, related_name="departments")
    name = models.CharField(max_length=140)
    code = models.CharField(max_length=32)
    head_name = models.CharField(max_length=120, blank=True)
    contact_email = models.EmailField(blank=True)

    class Meta:
        unique_together = ("municipality", "code")
        ordering = ["name"]

    def __str__(self) -> str:
        return f"{self.code} - {self.name}"


class Ward(TimeStampedModel):
    municipality = models.ForeignKey(Municipality, on_delete=models.CASCADE, related_name="wards")
    ward_number = models.PositiveIntegerField()
    name = models.CharField(max_length=120)
    zone = models.CharField(max_length=80, blank=True)
    center_latitude = models.FloatField()
    center_longitude = models.FloatField()
    boundary_geojson = models.JSONField(default=dict, blank=True)
    population_estimate = models.PositiveIntegerField(default=0)

    class Meta:
        unique_together = ("municipality", "ward_number")
        ordering = ["ward_number"]

    def __str__(self) -> str:
        return f"Ward {self.ward_number}: {self.name}"


class Role(TimeStampedModel):
    ROLE_CHOICES = [
        ("super_admin", "Super Administrator"),
        ("commissioner", "Municipal Commissioner"),
        ("engineer", "Road Maintenance Engineer"),
        ("inspector", "Field Inspector"),
        ("supervisor", "Department Supervisor"),
        ("contractor", "Maintenance Contractor"),
        ("analytics", "Analytical & Reporting Officer"),
        ("citizen", "Public Complaint User"),
    ]
    code = models.CharField(max_length=32, unique=True, choices=ROLE_CHOICES)
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    permissions_json = models.JSONField(default=list, blank=True)
    is_system = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class UserManager(BaseUserManager):
    def create_user(self, email: str, password: str | None = None, **extra_fields):
        if not email:
            raise ValueError("Email address is required.")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email: str, password: str | None = None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)
        role, _ = Role.objects.get_or_create(
            code="super_admin",
            defaults={"name": "Super Administrator", "description": "Full platform control"},
        )
        extra_fields.setdefault("role", role)
        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin, TimeStampedModel):
    email = models.EmailField(unique=True, db_index=True)
    full_name = models.CharField(max_length=140)
    phone = models.CharField(max_length=24, blank=True)
    employee_id = models.CharField(max_length=48, blank=True)
    role = models.ForeignKey(Role, on_delete=models.SET_NULL, null=True, blank=True, related_name="users")
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True, related_name="users")
    municipality = models.ForeignKey(Municipality, on_delete=models.SET_NULL, null=True, blank=True, related_name="users")
    assigned_wards = models.ManyToManyField(Ward, blank=True, related_name="assigned_users")
    avatar_initials = models.CharField(max_length=4, blank=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    last_login_ip = models.GenericIPAddressField(null=True, blank=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["full_name"]

    objects = UserManager()

    class Meta:
        ordering = ["full_name"]

    def save(self, *args, **kwargs):
        if not self.avatar_initials and self.full_name:
            parts = [p[0].upper() for p in self.full_name.split() if p]
            self.avatar_initials = "".join(parts[:2]) or "RE"
        super().save(*args, **kwargs)

    @property
    def role_code(self) -> str:
        return self.role.code if self.role else "citizen"

    def __str__(self) -> str:
        return f"{self.full_name} <{self.email}>"


class LoginActivity(TimeStampedModel):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="login_activities", null=True, blank=True)
    email_attempted = models.EmailField()
    success = models.BooleanField(default=False)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=255, blank=True)
    reason = models.CharField(max_length=120, blank=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "login activities"


class PasswordResetToken(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="reset_tokens")
    token = models.CharField(max_length=64, unique=True, db_index=True)
    expires_at = models.DateTimeField()
    used_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    @classmethod
    def issue(cls, user: User, ttl_minutes: int = 30) -> "PasswordResetToken":
        return cls.objects.create(
            user=user,
            token=secrets.token_urlsafe(32),
            expires_at=timezone.now() + timezone.timedelta(minutes=ttl_minutes),
        )

    @property
    def is_valid(self) -> bool:
        return self.used_at is None and self.expires_at > timezone.now()
