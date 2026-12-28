"""Unit tests for Wave 6 backend utilities and domain services."""

from __future__ import annotations

from apps.accounts.services import role_can
from apps.complaints.tracking import build_public_timeline, complaint_age_bucket
from apps.detection.summary import summarize_detection_batch
from apps.inspections.scoring import score_inspection_checklist
from apps.maintenance.estimators import estimate_repair_cost
from apps.maintenance.state_machine import can_transition
from apps.model_registry.comparison import compare_eval_metrics
from apps.notifications.digest import build_notification_digest
from apps.roads.chainage import split_road_chainages, validate_chainage_ranges
from apps.severity.calibration import compute_estimation_delta
from utilities.geo import compute_bbox, is_valid_wgs84, is_within_india, polyline_length_km
from utilities.validators import is_valid_indian_phone, is_valid_road_code, sanitize_filename


def test_geo_validators_and_rbac_matrix():
    assert is_valid_wgs84(17.4, 78.4) and is_within_india(17.4, 78.4)
    assert not is_within_india(51.5, -0.1)
    assert polyline_length_km([(17.40, 78.40), (17.41, 78.40)]) > 1.0
    assert compute_bbox([(17.4, 78.4), (17.5, 78.6)])["max_lat"] == 17.5

    assert is_valid_road_code("RD-W12-001")
    assert not is_valid_road_code("BADCODE")
    assert is_valid_indian_phone("+91 9848012345")
    assert sanitize_filename("my bad/file?.jpg") == "my_bad_file_.jpg"
    assert role_can("super_admin", "anything")
    assert not role_can("citizen", "approve_repairs")


def test_chainage_summary_severity_and_inspection_scoring():
    segs = split_road_chainages(1.2, 0.5)
    assert len(segs) == 3 and validate_chainage_ranges(segs) == []
    assert len(validate_chainage_ranges([(0.0, 0.8), (0.5, 1.2)])) == 1

    summ = summarize_detection_batch([{"defect_code": "pothole", "confidence": 0.82}, {"defect_code": "pothole", "confidence": 0.42}])
    assert summ["total"] == 2 and summ["by_class"]["pothole"] == 2

    delta = compute_estimation_delta(1.0, 1.5)
    assert delta["bias"] == "underestimated"

    chk = score_inspection_checklist({"surface_potholes": True, "cracking_pattern": True})
    assert chk["is_complete"] is False and chk["completion_pct"] == 40.0


def test_maintenance_complaints_notifications_and_model_compare():
    est = estimate_repair_cost("pothole", 2.0)
    assert est["estimated_total_inr"] > 8500
    assert can_transition("verified", "approved")
    assert not can_transition("closed", "in_progress")

    assert complaint_age_bucket(18).startswith("15+")
    tl = build_public_timeline("assigned")
    assert any(s["key"] == "assigned" and s["active"] for s in tl)

    dig = build_notification_digest([{"is_read": False, "severity": "critical", "notification_type": "critical_damage"}])
    assert dig["critical_unread"] == 1

    cmp_res = compare_eval_metrics({"rmse": 8.0, "r2_score": 0.72}, {"rmse": 6.5, "r2_score": 0.81})
    assert cmp_res["verdict"] == "promote"
