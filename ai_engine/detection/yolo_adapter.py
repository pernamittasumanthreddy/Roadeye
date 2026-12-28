"""Modular YOLO object detection adapter with graceful OpenCV baseline fallback."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import cv2
import numpy as np

from ai_engine.constants import CALIBRATION_DISCLAIMER, DEFECT_CLASSES
from ai_engine.detection.cv_detector import DetectedDefect, DetectionOutput, RoadDefectCVDetector
from ai_engine.preprocessing.image_pipeline import (
    assess_image_quality,
    compute_dhash,
    enhance_road_image,
    resize_max_dim,
)

# Map common RDD2022 / custom YOLO class indices to RoadEye taxonomy
DEFAULT_YOLO_CLASS_MAP: dict[str, str] = {
    "D00": "longitudinal_crack",
    "D10": "transverse_crack",
    "D20": "alligator_crack",
    "D40": "pothole",
    "D43": "damaged_marking",
    "D44": "damaged_marking",
    "pothole": "pothole",
    "longitudinal_crack": "longitudinal_crack",
    "transverse_crack": "transverse_crack",
    "alligator_crack": "alligator_crack",
    "surface_deterioration": "surface_deterioration",
    "edge_damage": "edge_damage",
    "uneven_surface": "uneven_surface",
    "waterlogging": "waterlogging",
    "damaged_marking": "damaged_marking",
}


class YOLODetectorAdapter:
    """Loads local Ultralytics YOLO `.pt` weights if installed; otherwise delegates to CV baseline."""

    def __init__(
        self,
        weights_path: str | Path | None = None,
        confidence_threshold: float = 0.28,
        assumed_width_meters: float = 3.5,
    ) -> None:
        self.weights_path = Path(weights_path) if weights_path else None
        self.confidence_threshold = confidence_threshold
        self.assumed_width_meters = assumed_width_meters
        self._model: Any = None
        self._load_error: str | None = None
        self._fallback = RoadDefectCVDetector(
            confidence_threshold=confidence_threshold,
            assumed_width_meters=assumed_width_meters,
        )

        if self.weights_path and self.weights_path.exists():
            try:
                from ultralytics import YOLO  # type: ignore[import-not-found]

                self._model = YOLO(str(self.weights_path))
            except Exception as exc:  # pragma: no cover - depends on optional ultralytics install
                self._load_error = f"YOLO adapter unavailable ({exc}); using OpenCV CV baseline."
        elif self.weights_path:
            self._load_error = f"Configured weights not found at {self.weights_path}; using OpenCV CV baseline."

    @property
    def is_trained_weights_loaded(self) -> bool:
        return self._model is not None

    def detect(self, image_bgr: np.ndarray) -> DetectionOutput:
        if self._model is None:
            result = self._fallback.detect(image_bgr)
            if self._load_error:
                result.notices.insert(0, self._load_error)
            return result

        resized, _ = resize_max_dim(image_bgr, max_dim=1280)
        quality = assess_image_quality(resized)
        phash = compute_dhash(resized)
        enhanced = enhance_road_image(resized)
        img_h, img_w = enhanced.shape[:2]

        preds = self._model.predict(enhanced, conf=self.confidence_threshold, verbose=False)
        defects: list[DetectedDefect] = []
        seg_mask = np.zeros((img_h, img_w), dtype=np.uint8)
        px_per_m = img_w / max(self.assumed_width_meters, 0.5)

        for r in preds:
            names = getattr(r, "names", {})
            boxes = getattr(r, "boxes", None)
            if boxes is None:
                continue
            for box in boxes:
                cls_idx = int(box.cls[0].item())
                raw_name = str(names.get(cls_idx, "other_defect"))
                mapped = DEFAULT_YOLO_CLASS_MAP.get(raw_name, "other_defect")
                spec = DEFECT_CLASSES[mapped]
                conf = float(box.conf[0].item())
                x1, y1, x2, y2 = [int(round(v)) for v in box.xyxy[0].tolist()]
                x1, y1 = max(0, x1), max(0, y1)
                x2, y2 = min(img_w - 1, x2), min(img_h - 1, y2)
                bw, bh = max(1, x2 - x1), max(1, y2 - y1)
                area_px = float(bw * bh)
                cv2.rectangle(seg_mask, (x1, y1), (x2, y2), 255, -1)
                defects.append(
                    DetectedDefect(
                        defect_class=mapped,
                        display_name=spec.name,
                        confidence=conf,
                        bbox=(x1, y1, bw, bh),
                        bbox_norm=(x1 / img_w, y1 / img_h, bw / img_w, bh / img_h),
                        area_ratio=area_px / max(img_w * img_h, 1),
                        estimated_area_sqm=area_px / (px_per_m * px_per_m),
                        estimated_length_m=bh / px_per_m,
                        estimated_width_m=bw / px_per_m,
                        evidence={"raw_yolo_class": raw_name},
                    )
                )

        annotated = self._fallback._render_annotation(resized, defects, seg_mask)
        return DetectionOutput(
            engine_mode="trained_yolo",
            model_name=f"YOLO ({self.weights_path.name if self.weights_path else 'custom'})",
            model_version="custom-pt",
            image_width=img_w,
            image_height=img_h,
            perceptual_hash=phash,
            quality=quality,
            defects=defects,
            enhanced_bgr=enhanced,
            annotated_bgr=annotated,
            segmentation_mask=seg_mask,
            notices=[CALIBRATION_DISCLAIMER, *quality.warnings],
        )
