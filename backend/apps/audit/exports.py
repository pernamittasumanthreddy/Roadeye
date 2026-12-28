"""JSON compliance snapshot exporter for audit trails and system settings."""

from __future__ import annotations

from typing import Any

from django.utils import timezone

from apps.audit.models import AuditLog, SystemSetting


def build_audit_snapshot(limit: int = 250) -> dict[str, Any]:
    logs = list(
        AuditLog.objects.select_related("user")
        .order_by("-created_at")[: max(1, min(limit, 1000))]
        .values("id", "user__email", "action", "resource_type", "status_code", "ip_address", "created_at")
    )
    settings_rows = list(
        SystemSetting.objects.order_by("category", "key").values("key", "category", "value_json", "description")
    )
    return {
        "generated_at": timezone.now().isoformat(),
        "log_count": len(logs),
        "logs": [
            {**row, "id": str(row["id"]), "created_at": row["created_at"].isoformat()}
            for row in logs
        ],
        "settings": settings_rows,
    }
