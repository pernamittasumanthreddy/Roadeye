"""Comprehensive unit tests covering Wave 5 AI/ML modules."""

from __future__ import annotations

import cv2
import numpy as np
import pytest

from ai_engine.classification.cnn_classifier import extract_patch_features
from ai_engine.classification.feature_catalog import validate_feature_vector
from ai_engine.detection.box_utils import nms_xyxy, xywh_to_xyxy, xyxy_to_xywh, yolo_to_xyxy_px
from ai_engine.detection.edge_roughness import compute_edge_roughness
from ai_engine.detection.severity_rules import classify_area_band
from ai_engine.evaluation.pr_curve import compute_pr_and_ap11
from ai_engine.prediction.anomaly import detect_defect_spikes
from ai_engine.prediction.budget_optimizer import optimize_repair_plan
from ai_engine.preprocessing.blur_detector import is_frame_usable
from ai_engine.preprocessing.glare_mask import suppress_glare_inpaint
from ai_engine.preprocessing.perspective import warp_birds_eye
from ai_engine.preprocessing.tile_splitter import remap_tile_bbox, split_into_tiles
from ai_engine.segmentation.dice_iou import evaluate_binary_mask


def test_blur_glare_perspective_and_tiling():
    img = np.full((240, 320, 3), 120, dtype=np.uint8)
    cv2.rectangle(img, (40, 40), (140, 140), (30, 30, 30), 3)
    blur = is_frame_usable(img)
    assert "tenengrad" in blur and "fft_high_freq_ratio" in blur

    img[10:25, 10:25] = 255
    cleaned, glare_r = suppress_glare_inpaint(img)
    assert cleaned.shape == img.shape and glare_r > 0

    warped, mat = warp_birds_eye(img, output_size=(200, 160))
    assert warped.shape == (160, 200, 3) and mat.shape == (3, 3)

    tiles = split_into_tiles(img, tile_size=180, overlap=40)
    assert len(tiles) >= 4
    assert remap_tile_bbox((5, 6, 20, 20), tiles[0]) == (5, 6, 20, 20)


def test_boxes_edge_roughness_and_severity_rules():
    assert xyxy_to_xywh(xywh_to_xyxy((10, 20, 30, 40))) == (10, 20, 30, 40)
    assert yolo_to_xyxy_px(0.5, 0.5, 0.5, 0.5, 100, 100) == pytest.approx((25, 25, 75, 75))
    kept = nms_xyxy([(0, 0, 10, 10), (1, 1, 11, 11), (50, 50, 60, 60)], [0.9, 0.7, 0.8], iou_threshold=0.4)
    assert kept == [0, 2]

    rough = compute_edge_roughness(np.full((200, 300, 3), 120, dtype=np.uint8))
    assert rough["status"] == "intact"
    assert classify_area_band("pothole", 1.2) == "critical"
    assert classify_area_band("pothole", 0.05) == "low"


def test_features_masks_anomaly_budget_and_pr():
    feats = extract_patch_features(np.full((64, 64, 3), 110, dtype=np.uint8))
    assert validate_feature_vector(feats)["valid"] is True

    m1 = np.zeros((20, 20), dtype=np.uint8)
    m1[5:15, 5:15] = 1
    m2 = np.zeros((20, 20), dtype=np.uint8)
    m2[5:15, 5:15] = 1
    assert evaluate_binary_mask(m1, m2)["iou"] == 1.0

    spikes = detect_defect_spikes([10, 11, 9, 10, 40], z_threshold=1.8)
    assert spikes[-1]["is_spike"] is True

    plan = optimize_repair_plan(
        [
            {"id": "A", "priority_score": 90, "estimated_cost_inr": 100000},
            {"id": "B", "priority_score": 60, "estimated_cost_inr": 50000},
            {"id": "C", "priority_score": 40, "estimated_cost_inr": 120000},
        ],
        budget_inr=160000,
    )
    assert plan["selected_count"] == 2 and plan["deferred_count"] == 1

    pr = compute_pr_and_ap11([1, 0, 1, 0, 1], [0.95, 0.8, 0.7, 0.3, 0.6])
    assert 0.5 < float(pr["ap11"]) <= 1.0
