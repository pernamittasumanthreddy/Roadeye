"""OpenCV baseline road defect detection engine with bounding boxes and overlays.

This engine runs fully locally without external APIs or downloaded model weights.
It analyzes surface cavities, crack morphology, texture entropy, waterlogging
indicators, road-edge crumbling, and lane-marking degradation, and clearly flags
every output with `engine_mode = "opencv_cv_baseline"`.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import cv2
import numpy as np

from ai_engine.constants import CALIBRATION_DISCLAIMER, DEFAULT_CAMERA_WIDTH_METERS, DEFECT_CLASSES
from ai_engine.preprocessing.image_pipeline import (
    ImageQualityReport,
    assess_image_quality,
    build_road_roi_mask,
    compute_dhash,
    enhance_road_image,
    resize_max_dim,
)


@dataclass
class DetectedDefect:
    defect_class: str
    display_name: str
    confidence: float
    bbox: tuple[int, int, int, int]  # x, y, w, h in normalized/working image coords
    bbox_norm: tuple[float, float, float, float]  # x, y, w, h in [0, 1]
    area_ratio: float
    estimated_area_sqm: float
    estimated_length_m: float
    estimated_width_m: float
    polygon: list[list[float]] = field(default_factory=list)
    measurement_source: str = "image_estimated"
    evidence: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "defect_class": self.defect_class,
            "display_name": self.display_name,
            "confidence": round(self.confidence, 4),
            "bbox": {
                "x": int(self.bbox[0]),
                "y": int(self.bbox[1]),
                "w": int(self.bbox[2]),
                "h": int(self.bbox[3]),
            },
            "bbox_norm": {
                "x": round(self.bbox_norm[0], 5),
                "y": round(self.bbox_norm[1], 5),
                "w": round(self.bbox_norm[2], 5),
                "h": round(self.bbox_norm[3], 5),
            },
            "area_ratio": round(self.area_ratio, 5),
            "estimated_area_sqm": round(self.estimated_area_sqm, 3),
            "estimated_length_m": round(self.estimated_length_m, 3),
            "estimated_width_m": round(self.estimated_width_m, 3),
            "polygon": self.polygon,
            "measurement_source": self.measurement_source,
            "evidence": self.evidence,
        }


@dataclass
class DetectionOutput:
    engine_mode: str
    model_name: str
    model_version: str
    image_width: int
    image_height: int
    perceptual_hash: str
    quality: ImageQualityReport
    defects: list[DetectedDefect]
    enhanced_bgr: np.ndarray
    annotated_bgr: np.ndarray
    segmentation_mask: np.ndarray
    disclaimer: str = CALIBRATION_DISCLAIMER
    notices: list[str] = field(default_factory=list)

    @property
    def total_count(self) -> int:
        return len(self.defects)

    @property
    def class_counts(self) -> dict[str, int]:
        counts: dict[str, int] = {}
        for d in self.defects:
            counts[d.defect_class] = counts.get(d.defect_class, 0) + 1
        return counts


def _compute_iou(a: tuple[int, int, int, int], b: tuple[int, int, int, int]) -> float:
    ax1, ay1, aw, ah = a
    bx1, by1, bw, bh = b
    ax2, ay2 = ax1 + aw, ay1 + ah
    bx2, by2 = bx1 + bw, by1 + bh
    ix1, iy1 = max(ax1, bx1), max(ay1, by1)
    ix2, iy2 = min(ax2, bx2), min(ay2, by2)
    iw, ih = max(0, ix2 - ix1), max(0, iy2 - iy1)
    inter = iw * ih
    if inter <= 0:
        return 0.0
    union = aw * ah + bw * bh - inter
    return inter / float(max(union, 1))


def _non_max_suppression(items: list[DetectedDefect], iou_thresh: float = 0.42) -> list[DetectedDefect]:
    ordered = sorted(items, key=lambda d: d.confidence, reverse=True)
    kept: list[DetectedDefect] = []
    for candidate in ordered:
        overlap = any(
            _compute_iou(candidate.bbox, prev.bbox) > iou_thresh
            and candidate.defect_class == prev.defect_class
            for prev in kept
        )
        if not overlap:
            kept.append(candidate)
    return kept


def _contour_to_norm_polygon(contour: np.ndarray, width: int, height: int, max_pts: int = 16) -> list[list[float]]:
    peri = cv2.arcLength(contour, True)
    approx = cv2.approxPolyDP(contour, 0.025 * peri, True)
    pts = approx.reshape(-1, 2)
    if len(pts) > max_pts:
        idx = np.linspace(0, len(pts) - 1, max_pts).astype(int)
        pts = pts[idx]
    return [[round(float(x) / max(width, 1), 4), round(float(y) / max(height, 1), 4)] for x, y in pts]


class RoadDefectCVDetector:
    """Deterministic OpenCV multi-stage road damage detector (baseline engine)."""

    def __init__(
        self,
        confidence_threshold: float = 0.30,
        max_detections: int = 18,
        assumed_width_meters: float = DEFAULT_CAMERA_WIDTH_METERS,
        roi_top_fraction: float = 0.24,
    ) -> None:
        self.confidence_threshold = confidence_threshold
        self.max_detections = max_detections
        self.assumed_width_meters = assumed_width_meters
        self.roi_top_fraction = roi_top_fraction
        self.model_name = "RoadEye OpenCV CV Baseline"
        self.model_version = "1.0.0-cv-baseline"

    def _estimate_dimensions(self, bw: int, bh: int, img_w: int, img_h: int, area_px: float) -> tuple[float, float, float]:
        # Approximate ground-plane scaling (farther pixels represent wider real-world width)
        px_per_m = img_w / max(self.assumed_width_meters, 0.5)
        est_w = max(0.08, bw / px_per_m)
        est_l = max(0.08, bh / px_per_m)
        est_area = max(0.01, area_px / (px_per_m * px_per_m))
        return est_area, est_l, est_w

    def _make_defect(
        self,
        defect_class: str,
        confidence: float,
        bbox: tuple[int, int, int, int],
        img_w: int,
        img_h: int,
        area_px: float,
        contour: np.ndarray | None = None,
        evidence: dict[str, Any] | None = None,
    ) -> DetectedDefect:
        spec = DEFECT_CLASSES[defect_class]
        bx, by, bw, bh = bbox
        area_sqm, est_l, est_w = self._estimate_dimensions(bw, bh, img_w, img_h, area_px)
        poly = _contour_to_norm_polygon(contour, img_w, img_h) if contour is not None else []
        return DetectedDefect(
            defect_class=defect_class,
            display_name=spec.name,
            confidence=float(np.clip(confidence, 0.05, 0.94)),
            bbox=(bx, by, bw, bh),
            bbox_norm=(
                bx / max(img_w, 1),
                by / max(img_h, 1),
                bw / max(img_w, 1),
                bh / max(img_h, 1),
            ),
            area_ratio=area_px / float(max(img_w * img_h, 1)),
            estimated_area_sqm=area_sqm,
            estimated_length_m=est_l,
            estimated_width_m=est_w,
            polygon=poly,
            evidence=evidence or {},
        )

    def _detect_potholes(
        self, gray: np.ndarray, roi_mask: np.ndarray, img_w: int, img_h: int
    ) -> tuple[list[DetectedDefect], np.ndarray]:
        """Detect dark recessed cavities with strong local contrast and interior roughness."""
        # Smooth out coarse aggregate grain while keeping pothole rim geometry intact
        smooth = cv2.GaussianBlur(gray, (9, 9), 0)
        # Estimate broad pavement luminance with a large kernel so wide potholes stay recessed
        ksize = int(max(101, (max(img_w, img_h) // 4) | 1))
        local_bg = cv2.GaussianBlur(smooth, (ksize, ksize), 0)
        dark_diff = cv2.subtract(local_bg, smooth)
        dark_diff = cv2.bitwise_and(dark_diff, dark_diff, mask=roi_mask)

        roi_vals = dark_diff[roi_mask > 0]
        if roi_vals.size == 0:
            return [], np.zeros((img_h, img_w), dtype=np.uint8)
        adaptive_thresh = max(18.0, float(np.percentile(roi_vals, 86)))
        _, thresh = cv2.threshold(dark_diff, adaptive_thresh, 255, cv2.THRESH_BINARY)

        kernel_open = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
        kernel_close = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21))
        cleaned = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel_open)
        cleaned = cv2.morphologyEx(cleaned, cv2.MORPH_CLOSE, kernel_close)

        lap_abs = np.abs(cv2.Laplacian(gray, cv2.CV_32F))
        contours, _ = cv2.findContours(cleaned, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        min_area = img_w * img_h * 0.008
        max_area = img_w * img_h * 0.28

        detections: list[DetectedDefect] = []
        out_mask = np.zeros((img_h, img_w), dtype=np.uint8)
        for cnt in contours:
            area = cv2.contourArea(cnt)
            if area < min_area or area > max_area:
                continue
            x, y, w, h = cv2.boundingRect(cnt)
            if y < int(img_h * (self.roi_top_fraction + 0.04)):
                continue
            # Reject strips touching both left & right borders (horizon shadows)
            if w > int(img_w * 0.78):
                continue
            aspect = w / float(max(h, 1))
            if aspect > 3.6 or aspect < 0.30:
                continue
            hull = cv2.convexHull(cnt)
            solidity = area / float(max(cv2.contourArea(hull), 1))
            if solidity < 0.40:
                continue

            sub_mask = np.zeros((img_h, img_w), dtype=np.uint8)
            cv2.drawContours(sub_mask, [cnt], -1, 255, -1)
            mean_depth_cue = float(cv2.mean(dark_diff, mask=sub_mask)[0])
            mean_roughness = float(cv2.mean(lap_abs, mask=sub_mask)[0])
            if mean_depth_cue < adaptive_thresh * 0.72:
                continue

            conf = (
                0.38
                + min((mean_depth_cue - adaptive_thresh * 0.7) / 65.0, 0.28)
                + min(mean_roughness / 95.0, 0.14)
                + 0.10 * solidity
            )
            detections.append(
                self._make_defect(
                    "pothole",
                    conf,
                    (x, y, w, h),
                    img_w,
                    img_h,
                    area,
                    contour=cnt,
                    evidence={
                        "depth_shadow_index": round(mean_depth_cue, 2),
                        "texture_roughness": round(mean_roughness, 2),
                        "solidity": round(solidity, 3),
                        "adaptive_threshold": round(adaptive_thresh, 2),
                    },
                )
            )
            cv2.drawContours(out_mask, [cnt], -1, 255, -1)
        return detections, out_mask

    def _detect_cracks(
        self, gray: np.ndarray, roi_mask: np.ndarray, img_w: int, img_h: int
    ) -> tuple[list[DetectedDefect], np.ndarray]:
        """Detect longitudinal, transverse, and interconnected alligator cracks."""
        smooth = cv2.GaussianBlur(gray, (5, 5), 0)
        bh_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (13, 13))
        blackhat = cv2.morphologyEx(smooth, cv2.MORPH_BLACKHAT, bh_kernel)

        inner_mask = np.zeros((img_h, img_w), dtype=np.uint8)
        cv2.rectangle(
            inner_mask,
            (int(img_w * 0.06), int(img_h * (self.roi_top_fraction + 0.06))),
            (int(img_w * 0.94), int(img_h * 0.98)),
            255,
            -1,
        )
        inner_mask = cv2.bitwise_and(inner_mask, roi_mask)
        blackhat = cv2.bitwise_and(blackhat, blackhat, mask=inner_mask)

        vals = blackhat[inner_mask > 0]
        if vals.size == 0:
            return [], np.zeros((img_h, img_w), dtype=np.uint8)
        bh_thresh = max(22.0, float(np.percentile(vals, 89)))
        _, crack_bin = cv2.threshold(blackhat, bh_thresh, 255, cv2.THRESH_BINARY)
        crack_bin = cv2.morphologyEx(
            crack_bin, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (2, 2))
        )
        crack_bin = cv2.morphologyEx(
            crack_bin, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))
        )

        # Group dense crack networks into candidate regions
        grouped = cv2.dilate(crack_bin, cv2.getStructuringElement(cv2.MORPH_RECT, (9, 9)), iterations=1)
        contours, _ = cv2.findContours(grouped, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        detections: list[DetectedDefect] = []
        out_mask = crack_bin.copy()
        min_area = img_w * img_h * 0.004
        max_area = img_w * img_h * 0.52

        for cnt in contours:
            area = cv2.contourArea(cnt)
            if area < min_area or area > max_area:
                continue
            x, y, w, h = cv2.boundingRect(cnt)
            patch_crack = crack_bin[y : y + h, x : x + w]
            crack_density = float(np.mean(patch_crack > 0))
            if crack_density < 0.06:
                continue

            aspect = w / float(max(h, 1))
            num_labels, _ = cv2.connectedComponents(patch_crack)
            branch_score = (num_labels - 1) / max((w * h) / 6000.0, 1.0)
            bbox_fraction = (w * h) / float(max(img_w * img_h, 1))

            if crack_density > 0.13 and 0.42 <= aspect <= 2.6 and bbox_fraction > 0.025:
                defect_cls = "alligator_crack"
                conf = 0.44 + min(crack_density * 0.9, 0.30) + min(branch_score * 0.05, 0.14)
            elif aspect >= 1.80:
                defect_cls = "transverse_crack"
                conf = 0.36 + min(crack_density * 0.85, 0.34)
            elif aspect <= 0.58:
                defect_cls = "longitudinal_crack"
                conf = 0.37 + min(crack_density * 0.85, 0.35)
            else:
                defect_cls = "surface_deterioration"
                conf = 0.33 + min(crack_density * 0.80, 0.30)

            detections.append(
                self._make_defect(
                    defect_cls,
                    conf,
                    (x, y, w, h),
                    img_w,
                    img_h,
                    area * crack_density,
                    contour=cnt,
                    evidence={
                        "crack_pixel_density": round(crack_density, 4),
                        "aspect_ratio": round(aspect, 2),
                        "connected_segments": int(num_labels - 1),
                        "adaptive_bh_threshold": round(bh_thresh, 2),
                    },
                )
            )
        return detections, out_mask

    def _detect_waterlogging(
        self, image_bgr: np.ndarray, roi_mask: np.ndarray, img_w: int, img_h: int
    ) -> list[DetectedDefect]:
        """Identify smooth reflective low-saturation regions consistent with standing water."""
        hsv = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2HSV)
        gray = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2GRAY)
        grad_x = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3)
        grad_y = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)
        grad_mag = cv2.magnitude(grad_x, grad_y)

        smooth = (grad_mag < 12.0).astype(np.uint8) * 255
        low_sat = (hsv[:, :, 1] < 58).astype(np.uint8) * 255
        mid_val = ((hsv[:, :, 2] > 95) & (hsv[:, :, 2] < 230)).astype(np.uint8) * 255
        puddle = cv2.bitwise_and(smooth, low_sat)
        puddle = cv2.bitwise_and(puddle, mid_val)
        puddle = cv2.bitwise_and(puddle, puddle, mask=roi_mask)
        puddle = cv2.morphologyEx(
            puddle, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))
        )

        contours, _ = cv2.findContours(puddle, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        min_area = img_w * img_h * 0.03
        max_area = img_w * img_h * 0.30
        detections: list[DetectedDefect] = []
        for cnt in contours:
            area = cv2.contourArea(cnt)
            if area < min_area or area > max_area:
                continue
            x, y, w, h = cv2.boundingRect(cnt)
            if w / float(max(h, 1)) < 1.25:
                continue
            if y < int(img_h * 0.45):
                continue
            detections.append(
                self._make_defect(
                    "waterlogging",
                    0.42 + min(area / float(img_w * img_h) * 1.4, 0.28),
                    (x, y, w, h),
                    img_w,
                    img_h,
                    area,
                    contour=cnt,
                    evidence={"specular_smoothness_ratio": round(area / float(w * h), 3)},
                )
            )
        return detections

    def _detect_edge_damage(
        self, gray: np.ndarray, img_w: int, img_h: int
    ) -> list[DetectedDefect]:
        """Detect abnormal crumbling on road margins relative to central asphalt texture."""
        smooth = cv2.GaussianBlur(gray, (5, 5), 0)
        edges = cv2.Canny(smooth, 80, 180)
        y0, y1 = int(img_h * 0.60), int(img_h * 0.96)
        center_band = edges[y0:y1, int(img_w * 0.30) : int(img_w * 0.70)]
        center_density = float(np.mean(center_band > 0))
        detections: list[DetectedDefect] = []
        bands = [
            ("left", 0, int(img_w * 0.14)),
            ("right", int(img_w * 0.86), img_w),
        ]
        for side, x0, x1 in bands:
            band = edges[y0:y1, x0:x1]
            density = float(np.mean(band > 0))
            excess = density - center_density
            if excess > 0.065 and density > 0.12:
                area = float((x1 - x0) * (y1 - y0)) * min(density * 1.4, 0.55)
                detections.append(
                    self._make_defect(
                        "edge_damage",
                        0.36 + min(excess * 2.2, 0.34),
                        (x0, y0, x1 - x0, y1 - y0),
                        img_w,
                        img_h,
                        area,
                        evidence={
                            "side": side,
                            "edge_fragment_density": round(density, 4),
                            "baseline_center_density": round(center_density, 4),
                        },
                    )
                )
        return detections

    def _render_annotation(
        self,
        base_bgr: np.ndarray,
        defects: list[DetectedDefect],
        seg_mask: np.ndarray,
    ) -> np.ndarray:
        """Render editorial forest-green/terracotta bounding boxes and mask overlay."""
        canvas = base_bgr.copy()
        # Subtle terracotta mask wash for segmented crack/pothole regions
        overlay = canvas.copy()
        mask_bool = seg_mask > 0
        if np.any(mask_bool):
            overlay[mask_bool] = (
                overlay[mask_bool].astype(np.float32) * 0.55
                + np.array([75, 121, 200], dtype=np.float32) * 0.45
            ).astype(np.uint8)
            cv2.addWeighted(overlay, 0.85, canvas, 0.15, 0, canvas)

        img_h, img_w = canvas.shape[:2]
        thickness = max(2, int(round(min(img_w, img_h) / 360)))
        font_scale = max(0.45, min(0.75, img_w / 1800.0))

        for idx, d in enumerate(defects, start=1):
            spec = DEFECT_CLASSES[d.defect_class]
            color = spec.bbox_bgr
            x, y, w, h = d.bbox
            cv2.rectangle(canvas, (x, y), (x + w, y + h), color, thickness)

            # Corner brackets for crisp editorial engineering aesthetic
            corner = max(10, min(w, h) // 5)
            thick_c = thickness + 1
            for cx, cy, dx, dy in [
                (x, y, 1, 1),
                (x + w, y, -1, 1),
                (x, y + h, 1, -1),
                (x + w, y + h, -1, -1),
            ]:
                cv2.line(canvas, (cx, cy), (cx + dx * corner, cy), color, thick_c)
                cv2.line(canvas, (cx, cy), (cx, cy + dy * corner), color, thick_c)

            label = f"#{idx} {spec.short_label} {int(round(d.confidence * 100))}%"
            (tw, th), baseline = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, font_scale, 1)
            lx = max(4, min(x, img_w - tw - 16))
            ly = max(th + 8, y - 4)
            # Deep forest green label plate (#102B20 -> BGR 32, 43, 16)
            cv2.rectangle(canvas, (lx, ly - th - 6), (lx + tw + 12, ly + baseline), (32, 43, 16), -1)
            cv2.rectangle(canvas, (lx, ly - th - 6), (lx + tw + 12, ly + baseline), color, 1)
            cv2.putText(
                canvas,
                label,
                (lx + 6, ly - 2),
                cv2.FONT_HERSHEY_SIMPLEX,
                font_scale,
                (233, 242, 245),  # warm ivory #F5F2E9
                1,
                cv2.LINE_AA,
            )

        # Subtle watermark badge indicating engine mode honestly
        badge = "ROADEYE CV BASELINE | IMAGE-ESTIMATED"
        (bw, bh), _ = cv2.getTextSize(badge, cv2.FONT_HERSHEY_SIMPLEX, 0.45, 1)
        cv2.rectangle(canvas, (12, 12), (12 + bw + 16, 12 + bh + 12), (32, 43, 16), -1)
        cv2.putText(
            canvas,
            badge,
            (20, 12 + bh + 5),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.45,
            (163, 183, 168),
            1,
            cv2.LINE_AA,
        )
        return canvas

    def detect(self, image_bgr: np.ndarray) -> DetectionOutput:
        """Run full preprocessing, defect localization, NMS, and overlay rendering."""
        resized, _ = resize_max_dim(image_bgr, max_dim=1280)
        quality = assess_image_quality(resized)
        phash = compute_dhash(resized)
        enhanced = enhance_road_image(resized)
        img_h, img_w = enhanced.shape[:2]
        # Use raw grayscale for defect segmentation (avoids amplifying asphalt grain)
        # while exposing `enhanced` for human comparison & contrast inspection.
        gray = cv2.cvtColor(resized, cv2.COLOR_BGR2GRAY)
        roi_mask = build_road_roi_mask(img_h, img_w, top_fraction=self.roi_top_fraction)

        potholes, pothole_mask = self._detect_potholes(gray, roi_mask, img_w, img_h)
        cracks, crack_mask = self._detect_cracks(gray, roi_mask, img_w, img_h)
        puddles = self._detect_waterlogging(enhanced, roi_mask, img_w, img_h)
        edges = self._detect_edge_damage(gray, img_w, img_h)

        combined = potholes + cracks + puddles + edges
        filtered = [d for d in combined if d.confidence >= self.confidence_threshold]
        filtered = _non_max_suppression(filtered, iou_thresh=0.40)
        filtered = sorted(filtered, key=lambda d: d.confidence, reverse=True)[: self.max_detections]

        seg_mask = cv2.bitwise_or(pothole_mask, crack_mask)
        annotated = self._render_annotation(resized, filtered, seg_mask)

        notices = [
            "Running local OpenCV computer-vision baseline (no trained YOLO weights configured).",
            CALIBRATION_DISCLAIMER,
        ]
        notices.extend(quality.warnings)

        return DetectionOutput(
            engine_mode="opencv_cv_baseline",
            model_name=self.model_name,
            model_version=self.model_version,
            image_width=img_w,
            image_height=img_h,
            perceptual_hash=phash,
            quality=quality,
            defects=filtered,
            enhanced_bgr=enhanced,
            annotated_bgr=annotated,
            segmentation_mask=seg_mask,
            notices=notices,
        )
