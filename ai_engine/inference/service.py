"""Unified inference service consumed by Django REST endpoints and CLI scripts."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from ai_engine.detection.cv_detector import DetectionOutput
from ai_engine.detection.yolo_adapter import YOLODetectorAdapter
from ai_engine.preprocessing.image_pipeline import encode_image_jpg, load_image_bgr


class RoadEyeInferenceService:
    """Orchestrates preprocessing, detection, enhancement, and overlay encoding."""

    def __init__(self, weights_path: str | Path | None = None, confidence_threshold: float = 0.30) -> None:
        env_weights = weights_path or os.getenv("ROADEYE_YOLO_WEIGHTS_PATH") or None
        self.confidence_threshold = confidence_threshold
        self.detector = YOLODetectorAdapter(
            weights_path=env_weights,
            confidence_threshold=confidence_threshold,
        )

    def analyze_image(self, source: str | Path | bytes, confidence_threshold: float | None = None) -> tuple[DetectionOutput, bytes, bytes]:
        if confidence_threshold is not None:
            self.detector.confidence_threshold = confidence_threshold
            self.detector._fallback.confidence_threshold = confidence_threshold
        image_bgr = load_image_bgr(source)
        output = self.detector.detect(image_bgr)
        enhanced_jpg = encode_image_jpg(output.enhanced_bgr, quality=88)
        annotated_jpg = encode_image_jpg(output.annotated_bgr, quality=90)
        return output, enhanced_jpg, annotated_jpg

    def metadata(self) -> dict[str, Any]:
        return {
            "engine_mode": "trained_yolo" if self.detector.is_trained_weights_loaded else "opencv_cv_baseline",
            "trained_weights_loaded": self.detector.is_trained_weights_loaded,
            "weights_path": str(self.detector.weights_path) if self.detector.weights_path else None,
            "default_confidence_threshold": self.confidence_threshold,
        }
