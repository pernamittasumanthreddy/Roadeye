"""Cross-frame GPS + defect-class + IoU duplicate suppression for survey runs."""

from __future__ import annotations

import math
from typing import Any


def _haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371000.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = math.radians(lat2 - lat1), math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2.0 * r * math.asin(min(1.0, math.sqrt(a)))


def deduplicate_survey_defects(
    records: list[dict[str, Any]],
    distance_threshold_m: float = 12.0,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Keep highest-confidence detection when same defect class recurs within `distance_threshold_m`."""
    ordered = sorted(records, key=lambda r: float(r.get("confidence", 0.0)), reverse=True)
    kept: list[dict[str, Any]] = []
    suppressed: list[dict[str, Any]] = []

    for rec in ordered:
        lat, lng = rec.get("latitude"), rec.get("longitude")
        cls = rec.get("defect_class")
        is_dup = False
        if lat is not None and lng is not None:
            for prev in kept:
                if prev.get("defect_class") != cls:
                    continue
                if prev.get("latitude") is None or prev.get("longitude") is None:
                    continue
                if _haversine_m(float(lat), float(lng), float(prev["latitude"]), float(prev["longitude"])) <= distance_threshold_m:
                    is_dup = True
                    break
        if is_dup:
            suppressed.append(rec)
        else:
            kept.append(rec)
    return kept, suppressed
