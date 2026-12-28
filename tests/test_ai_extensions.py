"""Unit tests for augmentation, crack geometry, batch runner, dataset validator, and YOLO config."""

from __future__ import annotations

import cv2
import numpy as np

from ai_engine.datasets.validator import validate_yolo_directory, validate_yolo_label_lines
from ai_engine.detection.crack_metrics import analyze_crack_geometry
from ai_engine.inference.batch_runner import run_batch_folder
from ai_engine.preprocessing.augmentation import (
    AugBox,
    adjust_brightness_contrast,
    apply_training_augmentation,
    horizontal_flip,
    simulate_monsoon_rain,
)
from ai_engine.training.yolo_config import build_yolo_dataset_yaml, write_training_configs


def _blank_road() -> np.ndarray:
    return np.full((240, 320, 3), 128, dtype=np.uint8)


def test_augmentation_transforms_preserve_boxes():
    img = _blank_road()
    boxes = [AugBox(class_id=0, cx=0.25, cy=0.6, w=0.2, h=0.15)]
    flipped, fboxes = horizontal_flip(img, boxes)
    assert flipped.shape == img.shape
    assert abs(fboxes[0].cx - 0.75) < 1e-5
    bc = adjust_brightness_contrast(img, alpha=1.2, beta=10)
    assert bc.shape == img.shape
    rain = simulate_monsoon_rain(img, streaks=40, seed=1)
    assert rain.shape == img.shape
    aug, aboxes, ops = apply_training_augmentation(img, boxes, seed=9)
    assert aug.shape == img.shape and len(aboxes) == 1 and len(ops) >= 1


def test_crack_geometry_analysis():
    img = _blank_road()
    # Draw vertical longitudinal crack
    cv2.line(img, (160, 10), (162, 230), (20, 20, 20), 4)
    res = analyze_crack_geometry(img)
    assert 0.0 <= res["crack_density"] <= 1.0
    assert res["dominant_orientation"] in {"longitudinal", "diagonal", "multidirectional_fatigue", "transverse", "indeterminate"}


def test_batch_runner_generates_manifest(tmp_path):
    in_dir = tmp_path / "in"
    out_dir = tmp_path / "out"
    in_dir.mkdir()
    img = _blank_road()
    cv2.ellipse(img, (160, 175), (42, 28), 0, 0, 360, (25, 25, 25), -1)
    cv2.imwrite(str(in_dir / "frame1.jpg"), img)
    summary = run_batch_folder(in_dir, out_dir, confidence_threshold=0.25)
    assert summary["images_processed"] == 1
    assert (out_dir / "manifest.json").exists()
    assert (out_dir / "detections.csv").exists()


def test_yolo_dataset_validator_and_config(tmp_path):
    valid_cnt, errs, counts = validate_yolo_label_lines(["0 0.5 0.5 0.2 0.2", "99 0.5 0.5 0.2 0.2", "1 1.5 0.2 0.2 0.2"])
    assert valid_cnt == 1
    assert len(errs) == 2
    assert counts[0] == 1

    imgs = tmp_path / "images"
    lbls = tmp_path / "labels"
    imgs.mkdir()
    lbls.mkdir()
    cv2.imwrite(str(imgs / "r1.jpg"), _blank_road())
    (lbls / "r1.txt").write_text("0 0.5 0.6 0.3 0.2\n", encoding="utf-8")
    report = validate_yolo_directory(imgs, lbls)
    assert report.is_valid and report.valid_boxes == 1

    cfg = build_yolo_dataset_yaml(tmp_path)
    assert cfg["nc"] == 10
    d_yaml, t_yaml = write_training_configs(tmp_path, tmp_path / "cfg")
    assert d_yaml.exists() and t_yaml.exists()
