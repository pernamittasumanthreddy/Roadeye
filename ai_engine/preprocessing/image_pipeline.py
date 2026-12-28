"""Image preprocessing, quality diagnostics, perceptual hashing, and video extraction."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import cv2
import numpy as np


@dataclass
class ImageQualityReport:
    width: int
    height: int
    aspect_ratio: float
    brightness_mean: float
    contrast_std: float
    sharpness_laplacian: float
    glare_ratio: float
    is_blurry: bool
    is_low_light: bool
    is_overexposed: bool
    quality_score: float
    warnings: list[str]

    def to_dict(self) -> dict[str, Any]:
        return {
            "width": self.width,
            "height": self.height,
            "aspect_ratio": round(self.aspect_ratio, 3),
            "brightness_mean": round(self.brightness_mean, 2),
            "contrast_std": round(self.contrast_std, 2),
            "sharpness_laplacian": round(self.sharpness_laplacian, 2),
            "glare_ratio": round(self.glare_ratio, 4),
            "is_blurry": self.is_blurry,
            "is_low_light": self.is_low_light,
            "is_overexposed": self.is_overexposed,
            "quality_score": round(self.quality_score, 2),
            "warnings": self.warnings,
        }


def load_image_bgr(source: str | Path | bytes | np.ndarray) -> np.ndarray:
    """Load an image into BGR uint8 format from path, bytes, or numpy array."""
    if isinstance(source, np.ndarray):
        if source.ndim == 2:
            return cv2.cvtColor(source, cv2.COLOR_GRAY2BGR)
        if source.shape[2] == 4:
            return cv2.cvtColor(source, cv2.COLOR_BGRA2BGR)
        return source.copy()
    if isinstance(source, (bytes, bytearray)):
        arr = np.frombuffer(source, dtype=np.uint8)
        img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    else:
        img = cv2.imread(str(source), cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError("Unable to decode image data. Verify file format and integrity.")
    return img


def assess_image_quality(image_bgr: np.ndarray) -> ImageQualityReport:
    """Evaluate sharpness, exposure, contrast, and glare on a road frame."""
    h, w = image_bgr.shape[:2]
    gray = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2GRAY)
    brightness = float(np.mean(gray))
    contrast = float(np.std(gray))
    laplacian_var = float(cv2.Laplacian(gray, cv2.CV_64F).var())
    glare_ratio = float(np.mean(gray >= 245))

    is_blurry = laplacian_var < 65.0
    is_low_light = brightness < 55.0
    is_overexposed = brightness > 210.0 or glare_ratio > 0.12

    warnings: list[str] = []
    score = 100.0
    if is_blurry:
        score -= 28.0
        warnings.append("Motion blur or soft focus detected; crack recall may be reduced.")
    if is_low_light:
        score -= 22.0
        warnings.append("Low-light capture detected; CLAHE enhancement applied automatically.")
    if is_overexposed:
        score -= 18.0
        warnings.append("Excessive glare or overexposure detected on pavement surface.")
    if contrast < 28.0:
        score -= 12.0
        warnings.append("Low tonal contrast; surface ravelling may blend into background.")
    if w < 480 or h < 320:
        score -= 15.0
        warnings.append("Low resolution input (<480x320); prefer >=1280x720 inspection photos.")

    return ImageQualityReport(
        width=w,
        height=h,
        aspect_ratio=w / max(h, 1),
        brightness_mean=brightness,
        contrast_std=contrast,
        sharpness_laplacian=laplacian_var,
        glare_ratio=glare_ratio,
        is_blurry=is_blurry,
        is_low_light=is_low_light,
        is_overexposed=is_overexposed,
        quality_score=max(0.0, min(100.0, score)),
        warnings=warnings,
    )


def resize_max_dim(image_bgr: np.ndarray, max_dim: int = 1280) -> tuple[np.ndarray, float]:
    """Resize while preserving aspect ratio if larger than max_dim."""
    h, w = image_bgr.shape[:2]
    largest = max(h, w)
    if largest <= max_dim:
        return image_bgr.copy(), 1.0
    scale = max_dim / float(largest)
    resized = cv2.resize(
        image_bgr,
        (int(round(w * scale)), int(round(h * scale))),
        interpolation=cv2.INTER_AREA,
    )
    return resized, scale


def enhance_road_image(image_bgr: np.ndarray) -> np.ndarray:
    """Apply bilateral denoising and CLAHE luminance enhancement in LAB space."""
    denoised = cv2.bilateralFilter(image_bgr, d=5, sigmaColor=40, sigmaSpace=40)
    lab = cv2.cvtColor(denoised, cv2.COLOR_BGR2LAB)
    l_ch, a_ch, b_ch = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=2.2, tileGridSize=(8, 8))
    l_eq = clahe.apply(l_ch)
    merged = cv2.merge((l_eq, a_ch, b_ch))
    return cv2.cvtColor(merged, cv2.COLOR_LAB2BGR)


def build_road_roi_mask(height: int, width: int, top_fraction: float = 0.28) -> np.ndarray:
    """Create a road-surface trapezoidal ROI mask suppressing sky, canopy, and upper facades."""
    mask = np.zeros((height, width), dtype=np.uint8)
    top_y = int(height * top_fraction)
    polygon = np.array(
        [
            [int(width * 0.16), top_y],
            [int(width * 0.84), top_y],
            [width - 1, height - 1],
            [0, height - 1],
        ],
        dtype=np.int32,
    )
    cv2.fillConvexPoly(mask, polygon, 255)
    return mask


def compute_dhash(image_bgr: np.ndarray, hash_size: int = 8) -> str:
    """Compute a 64-bit difference hash (hex) for duplicate image detection."""
    gray = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2GRAY)
    resized = cv2.resize(gray, (hash_size + 1, hash_size), interpolation=cv2.INTER_AREA)
    diff = resized[:, 1:] > resized[:, :-1]
    bits = diff.flatten().astype(np.uint8)
    value = 0
    for bit in bits:
        value = (value << 1) | int(bit)
    hex_len = (hash_size * hash_size) // 4
    return f"{value:0{hex_len}x}"


def hamming_distance_hex(hash_a: str, hash_b: str) -> int:
    """Compute Hamming distance between two equal-length hex perceptual hashes."""
    if not hash_a or not hash_b or len(hash_a) != len(hash_b):
        return 64
    xor_val = int(hash_a, 16) ^ int(hash_b, 16)
    return xor_val.bit_count()


def extract_video_frames(
    video_path: str | Path,
    output_dir: str | Path,
    interval_seconds: float = 1.5,
    max_frames: int = 24,
) -> list[dict[str, Any]]:
    """Extract evenly spaced frames from inspection footage using OpenCV."""
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise ValueError(f"Unable to open video file: {video_path}")

    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    step = max(1, int(round(fps * interval_seconds)))

    extracted: list[dict[str, Any]] = []
    frame_idx = 0
    saved_idx = 0

    try:
        while saved_idx < max_frames:
            ok, frame = cap.read()
            if not ok:
                break
            if frame_idx % step == 0:
                timestamp_sec = frame_idx / fps
                out_file = out_dir / f"frame_{saved_idx:04d}.jpg"
                cv2.imwrite(str(out_file), frame, [int(cv2.IMWRITE_JPEG_QUALITY), 88])
                extracted.append(
                    {
                        "frame_index": frame_idx,
                        "saved_index": saved_idx,
                        "timestamp_seconds": round(timestamp_sec, 2),
                        "path": str(out_file),
                        "width": int(frame.shape[1]),
                        "height": int(frame.shape[0]),
                    }
                )
                saved_idx += 1
            frame_idx += 1
            if total_frames and frame_idx >= total_frames:
                break
    finally:
        cap.release()

    return extracted


def encode_image_jpg(image_bgr: np.ndarray, quality: int = 88) -> bytes:
    ok, buf = cv2.imencode(".jpg", image_bgr, [int(cv2.IMWRITE_JPEG_QUALITY), quality])
    if not ok:
        raise RuntimeError("Failed to JPEG-encode processed image.")
    return buf.tobytes()
