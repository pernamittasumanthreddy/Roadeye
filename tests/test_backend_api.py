"""End-to-end Django REST API tests for RoadEye core workflows."""

from __future__ import annotations

import cv2
import numpy as np
import pytest
from apps.accounts.models import Municipality, Role, User, Ward
from apps.roads.models import Road
from apps.severity.models import evaluate_severity
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework.test import APIClient


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def seeded_env(db):
    muni = Municipality.objects.create(name="Test Municipal Corp", code="TMC", state="Telangana", city="Hyderabad")
    ward = Ward.objects.create(municipality=muni, ward_number=1, name="Central Ward", center_latitude=17.40, center_longitude=78.45)
    admin_role = Role.objects.create(code="super_admin", name="Super Administrator")
    eng_role = Role.objects.create(code="engineer", name="Road Engineer")
    admin = User.objects.create_user(email="admin@test.gov.in", password="StrongPassword123!", full_name="Admin User", role=admin_role, municipality=muni)
    engineer = User.objects.create_user(email="eng@test.gov.in", password="StrongPassword123!", full_name="Engineer User", role=eng_role, municipality=muni)
    road = Road.objects.create(
        road_code="RD-001",
        name="Test Arterial",
        category="arterial",
        surface_type="bituminous",
        municipality=muni,
        ward=ward,
        start_latitude=17.40,
        start_longitude=78.45,
        end_latitude=17.41,
        end_longitude=78.46,
        health_index=62.0,
        near_critical_infra=True,
    )
    return {"muni": muni, "ward": ward, "admin": admin, "engineer": engineer, "road": road}


def test_health_check_and_public_stats(api_client, seeded_env):
    resp = api_client.get("/api/v1/health/")
    assert resp.status_code == 200
    assert resp.data["status"] == "healthy"
    stats = api_client.get("/api/v1/public/stats/")
    assert stats.status_code == 200
    assert stats.data["registered_roads"] == 1


def test_auth_login_me_and_protected_access(api_client, seeded_env):
    # Unauthenticated blocked
    assert api_client.get("/api/v1/roads/").status_code == 401
    # Login
    login = api_client.post("/api/v1/auth/login/", {"email": "eng@test.gov.in", "password": "StrongPassword123!"}, format="json")
    assert login.status_code == 200
    token = login.data["access"]
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
    me = api_client.get("/api/v1/auth/me/")
    assert me.status_code == 200
    assert me.data["role_code"] == "engineer"


def test_severity_distinguishes_estimated_vs_verified():
    est = evaluate_severity("pothole", 0.85, 1.2, "arterial", prior_defect_count=2)
    ver = evaluate_severity("pothole", 0.85, 1.2, "arterial", prior_defect_count=2, verified_area_sqm=2.0)
    assert "image-estimated" in est["explanation"]
    assert "field-verified" in ver["explanation"]
    assert ver["score"] > est["score"]


def test_detection_workflow_and_exports(api_client, seeded_env):
    api_client.force_authenticate(user=seeded_env["engineer"])
    img = np.full((480, 640, 3), 130, dtype=np.uint8)
    cv2.ellipse(img, (320, 340), (95, 58), 0, 0, 360, (25, 25, 25), -1)
    ok, buf = cv2.imencode(".jpg", img)
    assert ok
    upload = SimpleUploadedFile("test_pothole.jpg", buf.tobytes(), content_type="image/jpeg")

    resp = api_client.post(
        "/api/v1/detection/analyze/",
        {"title": "Unit Test Scan", "road": str(seeded_env["road"].id), "image": upload, "confidence_threshold": "0.25"},
        format="multipart",
    )
    assert resp.status_code == 201
    assert resp.data["status"] == "completed"
    assert resp.data["engine_mode"] == "opencv_cv_baseline"
    job_id = resp.data["id"]

    pdf_resp = api_client.get(f"/api/v1/detection/jobs/{job_id}/export_pdf/")
    assert pdf_resp.status_code == 200
    assert pdf_resp["Content-Type"] == "application/pdf"

    csv_resp = api_client.get(f"/api/v1/detection/jobs/{job_id}/export_csv/")
    assert csv_resp.status_code == 200
    assert "text/csv" in csv_resp["Content-Type"]


def test_public_complaint_duplicate_detection_and_tracking(api_client, seeded_env):
    r1 = api_client.post(
        "/api/v1/public/complaints/",
        {
            "reporter_name": "Test Citizen",
            "title": "Large pothole near hospital gate",
            "description": "Causing bike accidents.",
            "landmark": "Hospital Main Gate",
            "ward": str(seeded_env["ward"].id),
            "latitude": 17.401,
            "longitude": 78.451,
        },
        format="json",
    )
    assert r1.status_code == 201
    tno = r1.data["tracking_number"]
    assert tno.startswith("RDE-")

    # Submit near-duplicate
    r2 = api_client.post(
        "/api/v1/public/complaints/",
        {
            "reporter_name": "Second Citizen",
            "title": "Large pothole near hospital gate",
            "description": "Still open.",
            "landmark": "Hospital Main Gate",
            "ward": str(seeded_env["ward"].id),
            "latitude": 17.4011,
            "longitude": 78.4511,
        },
        format="json",
    )
    assert r2.status_code == 201
    assert r2.data["possible_duplicate_of"] is not None

    # Public tracking does not leak email/phone/admin fields
    track = api_client.get(f"/api/v1/public/complaints/track/{tno}/")
    assert track.status_code == 200
    assert "reporter_email" not in track.data
    assert "reporter_phone" not in track.data


def test_work_order_priority_and_transition(api_client, seeded_env):
    api_client.force_authenticate(user=seeded_env["engineer"])
    wo = api_client.post(
        "/api/v1/work-orders/",
        {"title": "Patch Arterial Crater", "road": str(seeded_env["road"].id), "estimated_cost_inr": "125000.00"},
        format="json",
    )
    assert wo.status_code == 201
    assert wo.data["priority_score"] > 0
    assert "critical public infrastructure" in wo.data["priority_explanation"]
    wid = wo.data["id"]

    tr = api_client.post(f"/api/v1/work-orders/{wid}/transition/", {"status": "approved", "note": "Budget cleared"}, format="json")
    assert tr.status_code == 200
    assert tr.data["status"] == "approved"


def test_analytics_and_exports(api_client, seeded_env):
    api_client.force_authenticate(user=seeded_env["admin"])
    ov = api_client.get("/api/v1/analytics/overview/")
    assert ov.status_code == 200
    assert ov.data["kpis"]["registered_roads"] == 1
    assert api_client.get("/api/v1/analytics/export/csv/").status_code == 200
    assert api_client.get("/api/v1/analytics/export/xlsx/").status_code == 200
    assert api_client.get("/api/v1/analytics/export/pdf/").status_code == 200
    pred = api_client.get("/api/v1/analytics/predictive/")
    assert pred.status_code == 200
    assert "model_comparison" in pred.data
