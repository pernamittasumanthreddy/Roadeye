"""Pure geographic math helpers (bounds, centroid, polyline length) without external APIs."""

from __future__ import annotations

import math

# Approximate bounding box covering Republic of India
INDIA_LAT_RANGE = (6.5, 37.2)
INDIA_LNG_RANGE = (68.0, 97.5)


def is_valid_wgs84(lat: float, lng: float) -> bool:
    return -90.0 <= lat <= 90.0 and -180.0 <= lng <= 180.0


def is_within_india(lat: float, lng: float) -> bool:
    return INDIA_LAT_RANGE[0] <= lat <= INDIA_LAT_RANGE[1] and INDIA_LNG_RANGE[0] <= lng <= INDIA_LNG_RANGE[1]


def haversine_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = math.radians(lat2 - lat1), math.radians(lng2 - lng1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2.0 * r * math.asin(min(1.0, math.sqrt(a)))


def polyline_length_km(coords_lat_lng: list[tuple[float, float]]) -> float:
    if len(coords_lat_lng) < 2:
        return 0.0
    total = sum(
        haversine_km(a[0], a[1], b[0], b[1])
        for a, b in zip(coords_lat_lng, coords_lat_lng[1:])
    )
    return round(total, 3)


def compute_bbox(points: list[tuple[float, float]]) -> dict[str, float] | None:
    if not points:
        return None
    lats = [p[0] for p in points]
    lngs = [p[1] for p in points]
    return {"min_lat": min(lats), "max_lat": max(lats), "min_lng": min(lngs), "max_lng": max(lngs)}
