"""Road Health Index recalculation, CSV bulk import validation, and haversine spatial helpers."""

from __future__ import annotations

import csv
import io
import math
from typing import Any

from django.db import transaction
from django.utils import timezone

from apps.accounts.models import Municipality, Ward
from apps.roads.models import Road, RoadConditionHistory


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Return great-circle distance in kilometers between two WGS84 coordinates."""
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2.0 * r * math.asin(min(1.0, math.sqrt(a)))


def recalculate_road_health(road: Road, record_history: bool = True) -> dict[str, Any]:
    """Recompute Road Health Index (0–100) from active/verified detections and monsoon stress."""
    active_qs = road.damage_detections.exclude(verification_status="rejected").select_related("severity_assessment")
    penalty = 0.0
    critical_cnt = 0
    total_cnt = 0
    for det in active_qs:
        total_cnt += 1
        sev = getattr(det, "severity_assessment", None)
        if sev:
            if sev.level == "critical":
                penalty += 9.5
                critical_cnt += 1
            elif sev.level == "high":
                penalty += 5.5
            elif sev.level == "medium":
                penalty += 2.8
            else:
                penalty += 1.2
        else:
            penalty += 2.5

    monsoon_penalty = road.monsoon_exposure * 6.0
    new_health = round(max(12.0, min(98.0, 96.0 - penalty - monsoon_penalty)), 1)
    previous = round(float(road.health_index), 1)
    road.health_index = new_health
    road.save(update_fields=["health_index", "updated_at"])

    if record_history:
        RoadConditionHistory.objects.create(
            road=road,
            recorded_date=timezone.now().date(),
            health_index=new_health,
            defect_count=total_cnt,
            critical_defect_count=critical_cnt,
            notes="Automated Road Health Index recalculation.",
        )

    return {
        "road_id": str(road.id),
        "road_code": road.road_code,
        "previous_health_index": previous,
        "new_health_index": new_health,
        "active_defects": total_cnt,
        "critical_defects": critical_cnt,
    }


def import_roads_from_csv(csv_text: str, dry_run: bool = True) -> dict[str, Any]:
    """Validate and optionally bulk-import roads from UTF-8 CSV content."""
    reader = csv.DictReader(io.StringIO(csv_text))
    required = {"road_code", "name", "ward_number", "start_latitude", "start_longitude", "end_latitude", "end_longitude"}
    missing = required - set(reader.fieldnames or [])
    if missing:
        return {"ok": False, "errors": [f"Missing required columns: {', '.join(sorted(missing))}"], "created": 0, "valid_rows": 0}

    muni = Municipality.objects.first()
    if not muni:
        return {"ok": False, "errors": ["No municipality configured in database."], "created": 0, "valid_rows": 0}

    errors: list[str] = []
    to_create: list[Road] = []
    seen_codes: set[str] = set()

    for idx, row in enumerate(reader, start=2):
        code = (row.get("road_code") or "").strip()
        name = (row.get("name") or "").strip()
        if not code or not name:
            errors.append(f"Row {idx}: road_code and name are required.")
            continue
        if code in seen_codes or Road.objects.filter(road_code=code).exists():
            errors.append(f"Row {idx}: duplicate road_code '{code}'.")
            continue
        try:
            ward_num = int(row["ward_number"])
            ward = Ward.objects.get(municipality=muni, ward_number=ward_num)
            slat = float(row["start_latitude"])
            slng = float(row["start_longitude"])
            elat = float(row["end_latitude"])
            elng = float(row["end_longitude"])
        except (ValueError, Ward.DoesNotExist) as exc:
            errors.append(f"Row {idx}: invalid ward or coordinates ({exc}).")
            continue

        seen_codes.add(code)
        to_create.append(
            Road(
                road_code=code,
                name=name,
                category=(row.get("category") or "arterial").strip(),
                surface_type=(row.get("surface_type") or "bituminous").strip(),
                municipality=muni,
                ward=ward,
                length_km=float(row.get("length_km") or 1.0),
                width_meters=float(row.get("width_meters") or 7.5),
                start_latitude=slat,
                start_longitude=slng,
                end_latitude=elat,
                end_longitude=elng,
            )
        )

    created = 0
    if not dry_run and not errors and to_create:
        with transaction.atomic():
            Road.objects.bulk_create(to_create)
            created = len(to_create)

    return {
        "ok": len(errors) == 0,
        "dry_run": dry_run,
        "valid_rows": len(to_create),
        "created": created,
        "errors": errors,
    }
