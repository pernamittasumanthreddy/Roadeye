"""Unit tests for the RoadEye AI/ML engine."""

from __future__ import annotations

import numpy as np
import pytest

from ai_engine.evaluation.metrics import (
    bbox_iou,
    evaluate_classification,
    evaluate_detection_map50,
)
from ai_engine.inference.service import RoadEyeInferenceService
from ai_engine.prediction.predictive_models import (
    cluster_damage_hotspots,
    compare_deterioration_models,
    forecast_repair_demand,
)
from ai_engine.preprocessing.image_pipeline import (
    assess_image_quality,
    compute_dhash,
    enhance_road_image,
    hamming_distance_hex,
)


def _synthetic_pothole_frame() -> np.ndarray:
    rng = np.random.default_rng(7)
    img = np.full((480, 640, 3), 135, dtype=np.uint8)
    noise = rng.integers(-14, 15, size=img.shape, dtype=np.int16)
    img = np.clip(img.astype(np.int16) + noise, 0, 255).astype(np.uint8)
    # Draw a dark rough cavity simulating a pothole
    import cv2

    cv2.ellipse(img, (320, 330), (92, 54), 5, 0, 360, (42, 40, 38), -1)
    cv2.ellipse(img, (315, 326), (72, 36), 5, 0, 360, (24, 24, 22), -1)
    # Draw a crack line
    cv2.line(img, (180, 260), (260, 400), (25, 25, 25), 3)
    cv2.line(img, (260, 400), (300, 450), (25, 25, 25), 3)
    return img


def test_quality_and_enhancement():
    frame = _synthetic_pothole_frame()
    q = assess_image_quality(frame)
    assert q.width == 640 and q.height == 480
    assert 0 <= q.quality_score <= 100
    enhanced = enhance_road_image(frame)
    assert enhanced.shape == frame.shape


def test_dhash_similarity():
    frame = _synthetic_pothole_frame()
    h1 = compute_dhash(frame)
    h2 = compute_dhash(frame)
    assert len(h1) == 16
    assert hamming_distance_hex(h1, h2) == 0


def test_cv_inference_detects_synthetic_pothole():
    import cv2

    frame = _synthetic_pothole_frame()
    ok, buf = cv2.imencode(".jpg", frame)
    assert ok
    svc = RoadEyeInferenceService(confidence_threshold=0.25)
    out, enhanced_jpg, annotated_jpg = svc.analyze_image(buf.tobytes())
    assert out.engine_mode == "opencv_cv_baseline"
    assert len(enhanced_jpg) > 1000
    assert len(annotated_jpg) > 1000
    assert out.total_count >= 1
    assert any(d.defect_class in {"pothole", "longitudinal_crack", "alligator_crack", "surface_deterioration"} for d in out.defects)


def test_predictive_models_and_clustering():
    report = compare_deterioration_models()
    assert report["data_source"] == "synthetic_baseline"
    assert "random_forest" in report["models"]
    assert report["models"]["random_forest"]["r2"] > 0.5

    pts = [
        {"latitude": 17.4401, "longitude": 78.3489, "severity_score": 82, "severity_level": "critical"},
        {"latitude": 17.4412, "longitude": 78.3495, "severity_score": 76, "severity_level": "critical"},
        {"latitude": 17.4407, "longitude": 78.3502, "severity_score": 68, "severity_level": "high"},
        {"latitude": 17.3850, "longitude": 78.4867, "severity_score": 30, "severity_level": "low"},
    ]
    clusters = cluster_damage_hotspots(pts, eps_km=0.5, min_samples=3)
    assert len(clusters) == 1
    assert clusters[0]["damage_count"] == 3
    assert clusters[0]["risk_tier"] == "critical"

    forecast = forecast_repair_demand(
        [{"month": "2026-07", "count": 40}, {"month": "2026-08", "count": 44}, {"month": "2026-09", "count": 38}],
        horizon_months=4,
    )
    assert len(forecast) == 4
    assert all(f["upper"] >= f["predicted"] >= f["lower"] >= 0 for f in forecast)


def test_evaluation_metrics():
    assert bbox_iou((0, 0, 10, 10), (0, 0, 10, 10)) == pytest.approx(1.0)
    assert bbox_iou((0, 0, 10, 10), (20, 20, 10, 10)) == pytest.approx(0.0)
    cls_report = evaluate_classification(["pothole", "crack", "pothole"], ["pothole", "crack", "crack"])
    assert 0 <= cls_report["macro_f1"] <= 1
    det_report = evaluate_detection_map50(
        ground_truth=[{"image_id": "1", "label": "pothole", "bbox": [10, 10, 40, 40]}],
        predictions=[{"image_id": "1", "label": "pothole", "bbox": [12, 12, 40, 40], "confidence": 0.9}],
    )
    assert det_report["true_positives"] == 1
    assert det_report["precision"] == pytest.approx(1.0)
