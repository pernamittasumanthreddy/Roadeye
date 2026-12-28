"""Pixel-to-meter calibration helpers separating uncalibrated estimates from marker-calibrated sizes."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class CameraCalibration:
    image_width_px: int
    reference_width_meters: float = 3.5
    source: str = "uncalibrated_lane_assumption"

    @property
    def pixels_per_meter(self) -> float:
        return max(1.0, self.image_width_px / max(self.reference_width_meters, 0.2))

    def px_box_to_meters(self, width_px: float, height_px: float) -> dict[str, float | str]:
        ppm = self.pixels_per_meter
        w_m = max(0.01, width_px / ppm)
        l_m = max(0.01, height_px / ppm)
        return {
            "width_m": round(w_m, 3),
            "length_m": round(l_m, 3),
            "area_sqm": round(w_m * l_m, 3),
            "calibration_source": self.source,
        }


def calibrate_from_known_marker(marker_pixels: float, marker_meters: float, image_width_px: int) -> CameraCalibration:
    """Derive effective carriageway scale from an on-road reference target (e.g., 1 m ruler)."""
    if marker_pixels <= 0 or marker_meters <= 0:
        raise ValueError("Marker pixel span and physical length must be positive.")
    ppm = marker_pixels / marker_meters
    return CameraCalibration(
        image_width_px=image_width_px,
        reference_width_meters=image_width_px / ppm,
        source="physical_marker_calibrated",
    )
