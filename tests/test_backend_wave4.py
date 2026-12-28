"""Backend Wave 4 tests for readiness probe, pagination envelope, and audit snapshot exports."""

from __future__ import annotations

import pytest
from apps.audit.exports import build_audit_snapshot
from apps.audit.models import AuditLog, SystemSetting
from apps.audit.readiness import check_system_readiness
from utilities.pagination import RoadEyePagination


@pytest.mark.django_db
def test_readiness_probe_and_audit_snapshot():
    status = check_system_readiness()
    assert status["ready"] is True
    assert status["checks"]["database"] == "ok"
    assert status["checks"]["media_storage"] == "ok"

    AuditLog.objects.create(action="POST /api/v1/roads/", resource_type="roads", status_code=201)
    SystemSetting.objects.create(key="test_flag", value_json={"on": True}, category="test")
    snap = build_audit_snapshot(limit=10)
    assert snap["log_count"] >= 1
    assert any(s["key"] == "test_flag" for s in snap["settings"])


def test_pagination_class_defaults():
    p = RoadEyePagination()
    assert p.page_size == 25
    assert p.max_page_size == 100
