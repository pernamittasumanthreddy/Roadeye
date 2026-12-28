"""Security, RBAC authorization, and RoadEye API extension tests."""

from __future__ import annotations

import cv2
import numpy as np
import pytest
from apps.accounts.models import Municipality, Role, User, Ward
from apps.detection.models import DamageCategory, DamageDetection, InspectionImage
from apps.roads.models import Road
from apps.roads.services import haversine_km, import_roads_from_csv, recalculate_road_health
from apps.severity.models import SeverityAssessment
from django.core.exceptions import ValidationError
from rest_framework.test import APIClient
from utilities.security import verify_image_magic_bytes


@pytest.fixture
def rbac_env(db):
    muni = Municipality.objects.create(name="RBAC City", code="RBC", state="Telangana", city="Hyderabad")
    ward = Ward.objects.create(municipality=muni, ward_number=10, name="West Ward", center_latitude=17.42, center_longitude=78.40)
    admin_r = Role.objects.create(code="super_admin", name="Super Admin")
    eng_r = Role.objects.create(code="engineer", name="Road Engineer")
    cit_r = Role.objects.create(code="citizen", name="Citizen")
    admin = User.objects.create_user(email="adm@rbac.test", password="Password@123", full_name="Adm", role=admin_r, municipality=muni)
    eng = User.objects.create_user(email="eng@rbac.test", password="Password@123", full_name="Eng", role=eng_r, municipality=muni)
    cit = User.objects.create_user(email="cit@rbac.test", password="Password@123", full_name="Cit", role=cit_r, municipality=muni)
    road = Road.objects.create(
        road_code="RD-RBAC-1",
        name="Security Test Corridor",
        category="arterial",
        municipality=muni,
        ward=ward,
        start_latitude=17.4200,
        start_longitude=78.4000,
        end_latitude=17.4280,
        end_longitude=78.4100,
        health_index=90.0,
    )
    return {"muni": muni, "ward": ward, "admin": admin, "eng": eng, "cit": cit, "road": road}


def test_magic_byte_validation_blocks_spoofed_files():
    img = np.full((32, 32, 3), 100, dtype=np.uint8)
    ok, buf = cv2.imencode(".jpg", img)
    assert ok
    assert verify_image_magic_bytes(buf.tobytes()) == "jpeg"

    with pytest.raises(ValidationError):
        verify_image_magic_bytes(b"MZ\x90\x00FAKE_EXECUTABLE_CONTENT")
    with pytest.raises(ValidationError):
        verify_image_magic_bytes(b"<script>alert(1)</script>padding")
    with pytest.raises(ValidationError):
        verify_image_magic_bytes(b"tiny")


def test_citizen_cannot_mutate_roads_or_view_audit_logs(rbac_env):
    client = APIClient()
    client.force_authenticate(user=rbac_env["cit"])
    # Citizen blocked from creating roads or reading admin audit logs
    assert client.post("/api/v1/roads/", {"road_code": "HACK"}, format="json").status_code == 403
    assert client.get("/api/v1/audit/logs/").status_code == 403
    assert client.post("/api/v1/settings/", {"key": "evil"}, format="json").status_code == 403


def test_haversine_health_recalc_and_csv_import(rbac_env):
    dist = haversine_km(17.4200, 78.4000, 17.4280, 78.4100)
    assert 1.0 < dist < 2.0

    cat = DamageCategory.objects.create(code="pothole", name="Pothole", short_label="Pothole", base_severity_weight=0.95)
    img_obj = InspectionImage.objects.create(road=rbac_env["road"], original_image="uploads/images/x.jpg", image_width=100, image_height=100)
    det = DamageDetection.objects.create(image=img_obj, road=rbac_env["road"], category=cat, defect_code="pothole", confidence=0.9, bbox_x=0.1, bbox_y=0.1, bbox_w=0.2, bbox_h=0.2)
    SeverityAssessment.objects.create(detection=det, score=85.0, level="critical")

    res = recalculate_road_health(rbac_env["road"])
    assert res["new_health_index"] < 90.0
    assert res["critical_defects"] == 1

    csv_data = "road_code,name,ward_number,start_latitude,start_longitude,end_latitude,end_longitude\nRD-NEW-1,New Avenue,10,17.41,78.40,17.42,78.41\n"
    dry = import_roads_from_csv(csv_data, dry_run=True)
    assert dry["ok"] and dry["valid_rows"] == 1 and dry["created"] == 0
    real = import_roads_from_csv(csv_data, dry_run=False)
    assert real["ok"] and real["created"] == 1


def test_road_nearby_and_checklist_endpoints(rbac_env):
    client = APIClient()
    client.force_authenticate(user=rbac_env["eng"])
    nearby = client.get("/api/v1/roads/nearby/?lat=17.4205&lng=78.4005&radius_km=2")
    assert nearby.status_code == 200
    assert len(nearby.data["results"]) >= 1
    assert client.get("/api/v1/roads/ward_summary/").status_code == 200
    assert client.get("/api/v1/inspections/checklist_template/").status_code == 200
    assert client.get("/api/v1/work-orders/overdue/").status_code == 200
    assert client.get("/api/v1/complaints/sla_summary/").status_code == 200
