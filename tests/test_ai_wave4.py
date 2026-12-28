"""Unit tests for Wave 4 AI preprocessing, lane markings, waterlogging, and calibration."""

from __future__ import annotations

import cv2
import numpy as np
import pytest

from ai_engine.detection.calibration import CameraCalibration, calibrate_from_known_marker
from ai_engine.detection.marking_analyzer import analyze_lane_markings
from ai_engine.detection.waterlog_analyzer import analyze_waterlogging
from ai_engine.preprocessing.shadow_removal import estimate_shadow_coverage, normalize_road_shadows


def test_shadow_normalization_and_coverage():
    img = np.full((180, 240, 3), 150, dtype=np.uint8)
    img[:, :80] = 45  # cast shadow strip
    cov = estimate_shadow_coverage(img)
    assert 0.25 < cov < 0.45
    norm = normalize_road_shadows(img, kernel_size=31)
    assert norm.shape == img.shape


def test_lane_marking_visibility():
    blank = np.full((200, 300, 3), 90, dtype=np.uint8)
    missing = analyze_lane_markings(blank)
    assert missing["marking_condition"] == "missing_or_severely_worn"

    striped = blank.copy()
    cv2.rectangle(striped, (140, 90), (165, 195), (245, 245, 245), -1)
    vis = analyze_lane_markings(striped)
    assert vis["visibility_score"] > missing["visibility_score"]
    assert vis["stripe_segments_detected"] >= 1


def test_waterlogging_analyzer():
    rough = np.random.default_rng(3).integers(60, 190, size=(200, 300, 3), dtype=np.uint8)
    r1 = analyze_waterlogging(rough)
    assert r1["waterlogging_risk"] == "none_detected"

    puddle = np.full((200, 300, 3), 160, dtype=np.uint8)
    r2 = analyze_waterlogging(puddle)
    assert r2["coverage_ratio"] > 0.5
    assert r2["drainage_action_required"] is True


def test_pixel_to_meter_calibration():
    uncal = CameraCalibration(image_width_px=700, reference_width_meters=3.5)
    assert uncal.pixels_per_meter == pytest.approx(200.0)
    box = uncal.px_box_to_meters(100, 200)
    assert box["width_m"] == pytest.approx(0.5)
    assert box["length_m"] == pytest.approx(1.0)
    assert box["area_sqm"] == pytest.approx(0.5)

    cal = calibrate_from_known_marker(marker_pixels=150, marker_meters=0.5, image_width_px=1200)
    assert cal.source == "physical_marker_calibrated"
    assert cal.pixels_per_meter == pytest.approx(300.0)
    with pytest.raises(ValueError):
        calibrate_from_known_marker(0, 1.0, 1200)
